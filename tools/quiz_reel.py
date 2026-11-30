#!/usr/bin/env python3
"""생활 퀴즈 한 편 → 목소리 넣은 세로 릴스(1080×1920) — episode.json 의 "reel" 목록

사용
  python3 tools/quiz_reel.py <id>            음성(없으면 생성) + 프레임 + 렌더 → episodes/<id>/reel/reel.mp4, 대장 <id>-reel '검토대기'
  python3 tools/quiz_reel.py <id> --voices   음성만 만들기

- reel 항목: {"slide": 장 번호, "say": 읽을 문장, "countdown": 3(선택 — 그 장 뒤에 3·2·1 카운트다운과 삐 소리)}
- 목소리: 진행자 한 명(Gemini TTS Kore, 밝은 퀴즈 진행자 말투). 무료 등급 한도는 make_reel.py 와 같다.
- 배경 음악은 넣지 않는다(저작권). 효과음은 ffmpeg 로 만든 삐 소리만.
"""
import argparse, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from make_reel import synth, run, seconds   # noqa: E402
import cardnews                               # noqa: E402

VOICE, PITCH = "Kore", 1.0
STYLE = "Say in Korean in a bright, friendly, upbeat quiz show host voice, clear pronunciation"
FPS, PAD, MIN_SEG = 30, 0.45, 2.0


def make_voices(ep, d, force=False):
    d.mkdir(parents=True, exist_ok=True)
    for k, r in enumerate(ep["reel"], 1):
        mp3 = d / f"r{k:02d}.mp3"
        if mp3.exists() and not force:
            continue
        with tempfile.NamedTemporaryFile(suffix=".pcm") as f:
            f.write(synth(r["say"], VOICE, STYLE)); f.flush()
            af = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                  "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", f.name,
                 "-af", af, "-ar", "48000", "-b:a", "160k", str(mp3)])
        print(f"  {mp3.name} {seconds(mp3):.2f}s  {r['say']}")


def render(ep, eid):
    ed = ROOT / "episodes" / eid
    vd = ed / "reel" / "voice"
    cd_slide = next((r["slide"] for r in ep["reel"] if r.get("countdown")), None)
    cd_n = next((r["countdown"] for r in ep["reel"] if r.get("countdown")), 3)
    tmp = tempfile.mkdtemp()
    fr = cardnews.frames(ep, tmp, cd_slide, cd_n)

    segs, voices, beeps = [], [], []     # segs: (png, 초, 확대여부)  voices: (mp3, 시작초)  beeps: (시작초, 주파수, 길이)
    t = 0.0
    for k, r in enumerate(ep["reel"], 1):
        mp3 = vd / f"r{k:02d}.mp3"
        if not mp3.exists():
            sys.exit(f"음성 없음: {mp3} — 먼저 --voices")
        dur = max(seconds(mp3) + PAD + 0.2, MIN_SEG)
        if k == len(ep["reel"]):
            dur += 0.8
        if k > 1 and ep["reel"][k - 2].get("countdown"):
            beeps.append((t, 1320, 0.35))          # 정답 공개 '띵'
        segs.append((fr[f"s{r['slide']:02d}"], dur, True)); voices.append((mp3, t + 0.2)); t += dur
        if r.get("countdown"):
            for c in range(r["countdown"], 0, -1):
                segs.append((fr[f"s{r['slide']:02d}_cd{c}"], 1.0, False)); beeps.append((t, 880, 0.12)); t += 1.0

    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for png, dur, _ in segs:
        cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", png]
    for mp3, _ in voices:
        cmd += ["-i", str(mp3)]
    for _, f, d in beeps:
        cmd += ["-f", "lavfi", "-i", f"sine=frequency={f}:duration={d}"]
    fl = []
    for i, (_, dur, zoom) in enumerate(segs):
        n = int(round(dur * FPS))
        if zoom:   # 아주 천천히 확대(위 띠까지 같이 — 1.03배 이내라 글자가 잘리지 않는다)
            fl.append(f"[{i}:v]scale=2160:3840,zoompan=z='1+0.03*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                      f":d=1:s=1080x1920:fps={FPS},trim=end_frame={n},setsar=1[v{i}]")
        else:
            fl.append(f"[{i}:v]scale=1080:1920,fps={FPS},trim=end_frame={n},setsar=1[v{i}]")
    fl.append("".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0,format=yuv420p[v]")
    a0 = len(segs); parts = []
    for j, (_, st) in enumerate(voices):
        ms = int(st * 1000); fl.append(f"[{a0 + j}:a]aresample=48000,adelay={ms}|{ms}[va{j}]"); parts.append(f"[va{j}]")
    b0 = a0 + len(voices)
    for j, (st, _, _) in enumerate(beeps):
        ms = int(st * 1000)
        fl.append(f"[{b0 + j}:a]aresample=48000,volume=0.35,afade=t=out:st=0:d=0.35,adelay={ms}|{ms}[b{j}]"); parts.append(f"[b{j}]")
    fl.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=end={t:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    out = ed / "reel" / "reel.mp4"
    cmd += ["-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{t:.3f}", str(out)]
    run(cmd)
    print(f"{out.relative_to(ROOT)}  {seconds(out):.1f}s")
    return out


def register(ep, eid, out):
    led = ROOT / "data" / "posts.json"
    xs = json.loads(led.read_text()); rid = f"{eid}-reel"
    it = next((x for x in xs if x["id"] == rid), None)
    if it and it.get("status") in ("승인", "게시완료"):
        print(f"대장: {rid} 는 이미 {it['status']} — 건드리지 않음"); return
    new = {"id": rid, "title": f"{ep['title']} (릴스)", "caption": ep.get("reel_caption", ep["caption"]), "hashtags": ep["hashtags"],
           "files": [out.relative_to(ROOT).as_posix()], "kind": "reel", "no_fixed_tags": True, "status": "검토대기", "url": ""}
    if it:
        it.update(new)
    else:
        xs.append(new)
    led.write_text(json.dumps(xs, ensure_ascii=False, indent=1) + "\n")
    print(f"대장: {rid} → 검토대기")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("id"); ap.add_argument("--voices", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    ep = json.loads((ROOT / "episodes" / a.id / "episode.json").read_text())
    make_voices(ep, ROOT / "episodes" / a.id / "reel" / "voice", a.force)
    if not a.voices:
        out = render(ep, a.id)
        register(ep, a.id, out)
