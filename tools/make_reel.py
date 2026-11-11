#!/usr/bin/env python3
"""만화 한 편 → 목소리 넣은 세로 영상(릴스) — 숏폼 (b) 방식

사용
  python3 tools/make_reel.py <id>            episodes/<id>/out/NN.jpg(말풍선 합성본) + 대사 음성 → episodes/<id>/reel/reel.mp4
  python3 tools/make_reel.py <id> --voices   음성만 다시 만들기(이미 있으면 건너뜀, --force 로 강제)

- 컷마다 episode.json 의 texts 를 순서대로 읽는다(narration·speech). 화자별 목소리는 VOICES.
- 컷 길이 = 그 컷 대사 길이 합 + 쉼, 최소 2.2초. 컷 안에서 천천히 확대(Ken Burns), 아래는 흐린 같은 그림.
- 위쪽 370px 는 훅 제목 띠(노란 배지 + episode.json 의 hook 두 줄 + hook_en). 컷은 첫 장 제목 없이 말풍선만.
- 음성: Gemini TTS(키는 파일·채팅에 쓰지 않는다 — 환경변수 GEMINI_API_KEY 또는 작업 환경 프록시).
- 영상 파일(reel.mp4)은 게시 때만 커밋한다.
"""
import argparse, base64, json, os, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
# 화자 → (Gemini 목소리, 음높이 배율). 음높이를 살짝 올려 아기 동물 느낌을 낸다(속도는 유지).
VOICES = {
    "보리": ("Fenrir", 1.05),    # 강아지 · 남자 · 해맑고 신난 (Puck+음높이 1.18 은 발음이 뭉개진다는 영주 의견 → 교체, 음높이도 낮춤)
    "버터": ("Leda", 1.10),      # 고양이 · 여자 · 시크하고 새침한
    "집사": ("Achird", 1.0),     # 집사 · 다정한
    "narration": ("Kore", 1.0),  # 설명 칸
}
# 말투 지시(공식 형식 "Say ...: <대사>" — 지시문은 읽지 않고 말투만 바뀐다). 짧은 대사에서 모델이 글을 쓰려는 오류도 막는다.
STYLE = {
    "보리": "Say in Korean with a cute, bright, excited little boy puppy voice, playful and bouncy",
    "버터": "Say in Korean with a cute but cool little girl kitten voice, a bit sassy and unimpressed",
    "집사": "Say in Korean in a warm, gentle, friendly voice",
    "narration": "Say in Korean in a calm, soft storytelling voice",
}
GAP, TAIL, MIN_CUT, FPS = 0.25, 0.6, 2.2, 30


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"실패: {' '.join(map(str, cmd))[:200]}\n{r.stderr[-1500:]}")
    return r


def synth(text, voice, style=None):
    body = {"contents": [{"parts": [{"text": f"{style}: {text}" if style else text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    key = os.environ.get("GEMINI_API_KEY", "proxy-injected")
    for attempt in range(8):   # 무료 등급은 분당 3회 — 429면 안내된 시간만큼 기다렸다 다시
        r = subprocess.run(["curl", "-sS", "-m", "120", "-H", f"x-goog-api-key: {key}", "-H", "Content-Type: application/json",
                            "-d", "@-", API], input=json.dumps(body), capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except Exception:
            d = {}
        if d.get("error", {}).get("code") == 429:
            wait = 30
            for x in d["error"].get("details", []):
                if "retryDelay" in x:
                    wait = int(float(x["retryDelay"].rstrip("s"))) + 3
            if wait > 180:   # 하루 무료 한도를 다 쓴 경우 — 몇 시간 기다리지 않고 멈춘다
                sys.exit(f"TTS: 오늘 무료 한도를 다 썼습니다(약 {wait // 3600}시간 뒤 다시). 이미 만든 음성은 남아 있으니 그때 같은 명령을 다시 실행하세요.")
            print(f"    (무료 한도 대기 {wait}초)"); time.sleep(wait); continue
        try:
            return base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        except Exception:
            if attempt < 2:
                time.sleep(5); continue
            sys.exit(f"TTS 오류: {r.stdout[:400]} {r.stderr[-300:]}")
    sys.exit("TTS: 재시도 초과")


def seconds(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).stdout.strip())


def lines(ep):
    out = []
    for i, pn in enumerate(ep["panels"], 1):
        for j, t in enumerate(pn.get("texts", []), 1):
            if t["type"] in ("narration", "speech"):
                who = "narration" if t["type"] == "narration" else t.get("who", "집사")
                out.append({"cut": i, "id": f"{i:02d}-{j}", "who": who, "text": t["text"].replace("\n", " ")})
    return out


def make_voices(ep, d, force):
    d.mkdir(parents=True, exist_ok=True)
    for ln in lines(ep):
        mp3 = d / f"{ln['id']}.mp3"
        if mp3.exists() and not force:
            continue
        voice, pitch = VOICES.get(ln["who"], VOICES["집사"])
        with tempfile.NamedTemporaryFile(suffix=".pcm") as f:
            f.write(synth(ln["text"], voice, STYLE.get(ln["who"]))); f.flush()
            af = (f"asetrate={int(24000 * pitch)},aresample=24000,atempo={1 / pitch:.4f},"
                  "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse")
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", f.name,
                 "-af", af, "-ar", "48000", "-b:a", "160k", str(mp3)])
        print(f"  {mp3.name} [{ln['who']}·{voice}] {seconds(mp3):.2f}s  {ln['text']}")


TOP = 370   # 위쪽 훅 제목 띠 높이. 컷(1080×1350)은 그 아래에 놓인다.


def frames_and_band(ep, eid, tmp):
    """릴스용 컷(첫 장 제목 없이 말풍선만)과 위쪽 훅 제목 띠(투명 PNG)를 만든다."""
    sys.path.insert(0, str(ROOT / "tools"))
    from PIL import Image, ImageDraw
    import compose, comic_v2
    ed = ROOT / "episodes" / eid
    ep2 = dict(ep, no_title=True)
    n = len(ep["panels"]); out = []
    for i, pn in enumerate(ep["panels"], 1):
        src = compose.find_raw(ed, i)
        im = comic_v2.draw_panel(compose.cover(Image.open(src)), pn, ep2, i, n)
        f = tmp / f"f{i:02d}.png"; im.save(f); out.append(f)
    band = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, 0, 1080, TOP], fill=(18, 15, 22, 255))
    comic_v2.hook_block(band, ep, top=50)
    ImageDraw.Draw(band).rectangle([0, TOP, 1080, TOP + 4], fill=(255, 210, 63, 255))
    band.save(tmp / "band.png")
    return out, tmp / "band.png"


def render(ep, eid):
    ed = ROOT / "episodes" / eid
    vd, rd = ed / "reel" / "voice", ed / "reel"
    ls = lines(ep)
    n = len(ep["panels"])
    clips, audio_parts, t = [], [], 0.0
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        imgs, band = frames_and_band(ep, eid, tmp)
        for i in range(1, n + 1):
            cl = [x for x in ls if x["cut"] == i]
            dur, cursor = 0.35, 0.35
            for x in cl:
                s = seconds(vd / f"{x['id']}.mp3")
                audio_parts.append((vd / f"{x['id']}.mp3", t + cursor))
                cursor += s + GAP
            dur = max(MIN_CUT, cursor - GAP + TAIL)
            img = imgs[i - 1]
            frames = int(round(dur * FPS))
            # 9:16 화면: 뒤는 흐린 같은 그림, 앞은 4:5 컷이 천천히 확대(1.00→1.05)
            vf = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.06[bg];"
                  f"[0:v]scale=2160:2700,zoompan=z='1+0.05*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1350:fps={FPS}[fg];"
                  f"[bg][fg]overlay=0:{TOP}[x];[x][1:v]overlay=0:0,format=yuv420p[v]")
            out = tmp / f"c{i}.mp4"
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(img), "-i", str(band),
                 "-filter_complex", vf, "-map", "[v]", "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-r", str(FPS), str(out)])
            clips.append(out); t += frames / FPS
        lst = tmp / "list.txt"; lst.write_text("".join(f"file '{c}'\n" for c in clips))
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(tmp / "v.mp4")])
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        for p, _ in audio_parts:
            cmd += ["-i", str(p)]
        mix = ";".join(f"[{k}:a]aresample=48000,adelay={int(st * 1000)}:all=1[a{k}]" for k, (_, st) in enumerate(audio_parts))
        mix += ";" + "".join(f"[a{k}]" for k in range(len(audio_parts))) + f"amix=inputs={len(audio_parts)}:normalize=0,apad,atrim=end={t:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[a]"
        run(cmd + ["-filter_complex", mix, "-map", "[a]", "-ac", "2", "-ar", "48000", str(tmp / "a.wav")])
        rd.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp / "v.mp4"), "-i", str(tmp / "a.wav"), "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(rd / "reel.mp4")])
    print(f"{rd / 'reel.mp4'}  {t:.1f}s")


def register(ep, eid):
    """대장에 <id>-reel 항목을 '검토대기'로 올린다(이미 승인·게시된 항목은 건드리지 않는다)."""
    led = ROOT / "data" / "posts.json"
    xs = json.loads(led.read_text(encoding="utf-8"))
    rid = f"{eid}-reel"
    it = next((x for x in xs if x.get("id") == rid), None)
    if it and it.get("status") in ("승인", "게시완료"):
        print(f"대장의 {rid} 는 이미 '{it['status']}'"); return
    if not it:
        it = {"id": rid}; xs.append(it)
    hook = " ".join(ep.get("hook") or [ep.get("title", "")])
    cap = ep.get("reel_caption") or f"{hook} 🔊 소리 켜고 보세요!\n\n{ep.get('caption', '')}"
    it.update({"title": f"{ep.get('title', '')} (릴스)", "caption": cap, "hashtags": ep.get("hashtags", ""),
               "files": [f"episodes/{eid}/reel/reel.mp4"], "kind": "reel", "status": "검토대기", "url": ""})
    led.write_text(json.dumps(xs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"대장 등록: {rid} → 검토대기")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("id"); ap.add_argument("--voices", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    ep = json.loads((ROOT / "episodes" / a.id / "episode.json").read_text(encoding="utf-8"))
    make_voices(ep, ROOT / "episodes" / a.id / "reel" / "voice", a.force)
    if not a.voices:
        render(ep, a.id)
        register(ep, a.id)
