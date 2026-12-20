#!/usr/bin/env python3
"""생활 퀴즈 한 편 → 목소리 넣은 세로 릴스(1080×1920) — episode.json 의 "reel" 목록

사용
  python3 tools/quiz_reel.py <id>            음성(없으면 생성) + 프레임 + 렌더 → episodes/<id>/reel/reel.mp4, 대장 <id>-reel '검토대기'
  python3 tools/quiz_reel.py <id> --voices   음성만 만들기
  python3 tools/quiz_reel.py <id> --b        첫 화면 시험안(B안) → episodes/<id>/reel/reel_b.mp4 (대장에 올리지 않음)

- 첫 화면 A/B 번갈아 시험(2026-12-20 영주 '번갈아 시험해 주세요'): episode.json 에 "opening": "b" 가 있으면
  reel.mp4 를 B안(전체 화면 질문·0초 목소리·짧은 카운트다운·장 바뀔 때 '툭')으로 만든다. 없거나 "a" 면 지금 방식(A안).
  q021 부터 회차가 홀수면 "b", 짝수면 "a". 첫날 성적은 ig_publish.py report 가 A/B 로 나눠 보여 준다.

- reel 항목: {"slide": 장 번호, "say": 읽을 문장, "countdown": 3(선택 — 그 장 뒤에 3·2·1 카운트다운과 삐 소리),
             "shared": true(선택 — 매 편 똑같은 문장. 음성을 tools/voice_shared/ 에 두고 다시 쓴다)}
- 길이: **25초 안팎**(2026-12-12 영주 결정). 다섯 문장으로 쓴다 — ①질문(1장, countdown 3) ②정답(3장) ③이유 한 문장(4장)
  ④이렇게 하세요 한 문장(5장) ⑤댓글 안내(6장, shared). 한 문장은 20자 안팎(읽는 데 4초쯤), 28초를 넘으면 경고가 나온다.
- 음성 파일은 문장과 함께 voice/voices.json 에 적어 두고, 문장이 바뀌면 그 줄만 다시 만든다.
- 목소리: 진행자 한 명(Gemini TTS Kore, 밝은 퀴즈 진행자 말투). 무료 등급 한도는 make_reel.py 와 같다.
- 배경 음악은 넣지 않는다(저작권). 효과음은 ffmpeg 로 만든 삐 소리만.
"""
import argparse, hashlib, json, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from make_reel import synth, run, seconds   # noqa: E402
import cardnews                               # noqa: E402

VOICE, PITCH = "Kore", 1.0
STYLE = "Say in Korean in a bright, friendly, upbeat quiz show host voice, clear pronunciation"
FPS, PAD, MIN_SEG = 30, 0.3, 2.0
CD_STEP = 0.7            # 카운트다운 숫자 하나가 떠 있는 시간(초)
CD_STEP_B = 0.5          # B안 카운트다운(초)
TARGET, WARN = 25, 28    # 목표 길이·경고 길이(초)
SHARED = ROOT / "tools" / "voice_shared"


def make_voices(ep, d, force=False):
    d.mkdir(parents=True, exist_ok=True)
    idx = d / "voices.json"
    said = json.loads(idx.read_text()) if idx.exists() else {}
    for k, r in enumerate(ep["reel"], 1):
        mp3 = d / f"r{k:02d}.mp3"
        # 문장이 그대로면 다시 만들지 않는다(기록이 없는 예전 파일은 맞는 것으로 보고 기록만 남긴다)
        if mp3.exists() and not force and said.get(mp3.name, r["say"]) == r["say"]:
            said[mp3.name] = r["say"]; idx.write_text(json.dumps(said, ensure_ascii=False, indent=1) + "\n"); continue
        shared = SHARED / (hashlib.sha1(f"{VOICE}|{STYLE}|{r['say']}".encode()).hexdigest()[:12] + ".mp3")
        if r.get("shared") and shared.exists() and not force:
            shutil.copy(shared, mp3); said[mp3.name] = r["say"]
            idx.write_text(json.dumps(said, ensure_ascii=False, indent=1) + "\n")
            print(f"  {mp3.name} {seconds(mp3):.2f}s  (공용 음성) {r['say']}"); continue
        with tempfile.NamedTemporaryFile(suffix=".pcm") as f:
            f.write(synth(r["say"], VOICE, STYLE)); f.flush()
            af = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                  "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", f.name,
                 "-af", af, "-ar", "48000", "-b:a", "160k", str(mp3)])
        said[mp3.name] = r["say"]; idx.write_text(json.dumps(said, ensure_ascii=False, indent=1) + "\n")
        if r.get("shared"):
            SHARED.mkdir(parents=True, exist_ok=True); shutil.copy(mp3, shared)
        print(f"  {mp3.name} {seconds(mp3):.2f}s  {r['say']}")
    for f in d.glob("r*.mp3"):      # 문장 수가 줄었으면 남은 예전 파일을 지운다
        if int(f.stem[1:]) > len(ep["reel"]):
            f.unlink(); said.pop(f.name, None); idx.write_text(json.dumps(said, ensure_ascii=False, indent=1) + "\n")


def render(ep, eid, b=False, name="reel.mp4"):
    ed = ROOT / "episodes" / eid
    vd = ed / "reel" / "voice"
    cd_slide = next((r["slide"] for r in ep["reel"] if r.get("countdown")), None)
    cd_n = next((r["countdown"] for r in ep["reel"] if r.get("countdown")), 3)
    tmp = tempfile.mkdtemp()
    fr = cardnews.frames(ep, tmp, cd_slide, cd_n)
    if b:   # B안: 첫 문장(질문)은 전체 화면 질문 카드, 목소리는 0초부터, 카운트다운은 짧게, 장이 바뀔 때 '툭' 들어오는 움직임
        op = cardnews.opening_frames(ep, tmp, cd_n)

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
        first_b = b and k == 1 and r.get("countdown")
        png = op["open"] if first_b else fr[f"s{r['slide']:02d}"]
        if first_b:
            dur -= 0.2
        segs.append((png, dur, True)); voices.append((mp3, t + (0.0 if first_b else 0.2))); t += dur
        if r.get("countdown"):
            step = CD_STEP_B if b else CD_STEP
            for c in range(r["countdown"], 0, -1):
                cpng = op[f"open_cd{c}"] if first_b else fr[f"s{r['slide']:02d}_cd{c}"]
                segs.append((cpng, step, False)); beeps.append((t, 880, 0.12)); t += step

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
        if zoom and b:   # B안: 0.25초 동안 1.07배→1배로 '툭' 들어온 뒤 아주 천천히 확대
            p = int(FPS * 0.25)
            fl.append(f"[{i}:v]scale=2160:3840,zoompan=z='if(lt(on,{p}),1.07-0.07*on/{p},1+0.02*(on-{p})/{n})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                      f":d=1:s=1080x1920:fps={FPS},trim=end_frame={n},setsar=1[v{i}]")
        elif zoom:   # 아주 천천히 확대(위 띠까지 같이 — 1.03배 이내라 글자가 잘리지 않는다)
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
    out = ed / "reel" / name
    cmd += ["-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{t:.3f}", str(out)]
    run(cmd)
    sec = seconds(out)
    print(f"{out.relative_to(ROOT)}  {sec:.1f}s (목표 {TARGET}초 안팎)")
    if sec > WARN:
        print(f"주의: {WARN}초를 넘었습니다 — reel 문장을 줄이고 다시 만드세요.")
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
    ap.add_argument("--b", action="store_true", help="첫 화면 시험안(B안)만 만든다 — 대장에 올리지 않는다")
    a = ap.parse_args()
    ep = json.loads((ROOT / "episodes" / a.id / "episode.json").read_text())
    make_voices(ep, ROOT / "episodes" / a.id / "reel" / "voice", a.force)
    if not a.voices:
        if a.b:
            render(ep, a.id, True, "reel_b.mp4")
        else:
            out = render(ep, a.id, ep.get("opening") == "b")
            register(ep, a.id, out)
