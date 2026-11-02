"""에피소드 하나를 out/final.mp4, out/cover.jpg로 렌더한다 (작업지시서 6장).

사용법: python3 pipeline/render.py episodes/<id> [--cover-at 2.2]
순서: 문장 음성 배치(0.15초 간격·HOLD) → 배경음악(있으면) → -14 LUFS → 립싱크 레벨 →
      host.html로 30fps 프레임 캡처 → H.264+AAC(faststart, -preset veryfast) → 커버.
--stills 1.0,5.2 로 그 시각의 프레임만 미리 볼 수 있다(frames/, gitignore).
"""
import argparse
import functools
import http.server
import json
import math
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TAIL = 0.4  # 마지막 문장 뒤 여유(초)
TARGET_LUFS = -14.0


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr[-3000:]}")
    return r


def build_voice(ep, subs, total, out_wav):
    cues = subs["cues"]
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for c in cues:
        cmd += ["-i", str(ep / "audio" / f"{c['id']}.mp3")]
    parts = [f"[{i}:a]aresample=48000,adelay={round(c['start'] * 1000)}:all=1[a{i}]" for i, c in enumerate(cues)]
    mix = "".join(f"[a{i}]" for i in range(len(cues)))
    filt = ";".join(parts) + f";{mix}amix=inputs={len(cues)}:normalize=0,apad,atrim=end={total:.3f}[v]"
    run(cmd + ["-filter_complex", filt, "-map", "[v]", "-ac", "1", "-ar", "48000", str(out_wav)])


def add_music(music, voice_wav, total, out_wav):
    fade = max(0.0, total - 1.5)
    filt = (f"[1:a]aresample=48000,volume=0.18,afade=t=out:st={fade:.2f}:d=1.5,atrim=end={total:.3f}[m];"
            f"[0:a][m]amix=inputs=2:normalize=0:duration=first[o]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice_wav), "-stream_loop", "-1", "-i", str(music),
         "-filter_complex", filt, "-map", "[o]", "-ac", "1", str(out_wav)])


def measure_lufs(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"])
    return float(r.stderr[r.stderr.rindex("Summary:"):].split("I:")[1].split("LUFS")[0])


def loudnorm(src, dst):
    # 측정 → 이득 → 피크 제한(-1.5 dBFS) → 재측정 보정. (loudnorm 필터는 짧은 음성에서 dynamic 모드로 빠져 목표에 못 미침)
    limit = 10 ** (-1.5 / 20)
    gain = TARGET_LUFS - measure_lufs(src)
    for _ in range(5):
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af",
             f"volume={gain:.2f}dB,alimiter=limit={limit:.4f}:level=disabled", "-ar", "48000", "-ac", "2", str(dst)])
        err = TARGET_LUFS - measure_lufs(dst)
        print(f"loudness pass: gain {gain:+.2f} dB, off {err:+.2f} LU", file=sys.stderr)
        if abs(err) <= 0.3:
            return
        gain += err
    sys.exit(f"loudness did not converge (off by {err:.2f} LU)")


def mouth_levels(voice_wav, fps, frames):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(voice_wav), "-f", "s16le", "-ac", "1", "-ar", "48000", "-"],
                         capture_output=True, check=True).stdout
    n = 48000 // fps
    levels = []
    for f in range(frames):
        chunk = raw[f * n * 2:(f + 1) * n * 2]
        samples = [int.from_bytes(chunk[i:i + 2], "little", signed=True) for i in range(0, len(chunk) - 1, 2)]
        rms = math.sqrt(sum(s * s for s in samples) / len(samples)) if samples else 0
        db = 20 * math.log10(rms / 32768) if rms > 0 else -99
        levels.append(2 if db > -22 else 1 if db > -34 else 0)
    # 한 프레임짜리 깜빡임 제거 (3프레임 중앙값)
    return [sorted(levels[max(0, i - 1):i + 2])[len(levels[max(0, i - 1):i + 2]) // 2] for i in range(len(levels))]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--cover-at", type=float, default=2.2, help="커버로 쓸 훅 장면 시각(초)")
    ap.add_argument("--stills", help="영상 대신 이 시각들(쉼표 구분)의 프레임만 frames/에 PNG로 저장")
    args = ap.parse_args()
    ep = Path(args.episode).resolve()
    cfg = yaml.safe_load((ROOT / "config/channel.yaml").read_text(encoding="utf-8"))
    fps, show_en = cfg["video"]["fps"], bool(cfg["show_english_line_in_subtitle"])
    subs = json.loads((ep / "subtitles.json").read_text(encoding="utf-8"))
    total = subs["total"] + TAIL
    frames = math.ceil(total * fps)
    out = ep / "out"
    out.mkdir(exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        build_voice(ep, subs, total, tmp / "voice.wav")
        mixed = tmp / "voice.wav"
        if str(cfg.get("music", "none")) != "none":
            add_music(ROOT / "assets/music" / cfg["music"], tmp / "voice.wav", total, tmp / "mix.wav")
            mixed = tmp / "mix.wav"
        loudnorm(mixed, tmp / "audio.wav")
        levels = mouth_levels(tmp / "voice.wav", fps, frames)
        (ep / "audio" / "mouth.json").write_text(json.dumps({"fps": fps, "levels": levels}) + "\n", encoding="utf-8")

        httpd = serve()
        url = f"http://127.0.0.1:{httpd.server_port}/pipeline/host.html?ep={ep.name}"
        if args.stills:
            (ep / "frames").mkdir(exist_ok=True)
            for t in args.stills.split(","):
                png = ep / "frames" / f"t{float(t):06.2f}.png"
                run(["node", str(ROOT / "pipeline/frames.js"), url, "still", t, str(png), "1", "1" if show_en else "0"])
                print(png)
            return
        node = subprocess.Popen(["node", str(ROOT / "pipeline/frames.js"), url, "video", str(fps), str(frames), "1" if show_en else "0"],
                                stdout=subprocess.PIPE)
        enc = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-",
                              "-i", str(tmp / "audio.wav"), "-map", "0:v", "-map", "1:a",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps),
                              "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest",
                              str(out / "final.mp4")], stdin=node.stdout, capture_output=True, text=False)
        node.stdout.close()
        if node.wait() or enc.returncode:
            sys.exit(f"render failed: {enc.stderr.decode(errors='replace')[-2000:]}")
        run(["node", str(ROOT / "pipeline/frames.js"), url, "still", str(args.cover_at), str(out / "cover.jpg"), "0", "0"])
        httpd.shutdown()
    print(f"{out / 'final.mp4'}: {frames} frames, {total:.2f}s")
    print(f"{out / 'cover.jpg'}")


if __name__ == "__main__":
    if not shutil.which("ffmpeg") or not shutil.which("node"):
        sys.exit("ffmpeg and node are required")
    main()
