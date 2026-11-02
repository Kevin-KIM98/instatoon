"""script.md → 문장별 VO JSON, manifest.json → subtitles.json (작업지시서 5장).

사용법:
  python pipeline/subtitles.py extract episodes/<id>   # audio/vo.json 생성 (kokoro --json 입력)
  python pipeline/subtitles.py build episodes/<id>     # audio/manifest.json → subtitles.json
"""
import json
import re
import sys
from pathlib import Path

GAP = 0.15  # 문장 사이 간격(초), render.py와 같은 값
SCENE_RE = re.compile(r"^## (S\d+)\s*\|")


def options(script_path):
    """대본 머리(첫 장면 전)의 `LEAD: 0.4` 같은 설정. lead = 첫 문장 앞 무음(초), 훅 그림이 먼저 보이게."""
    o = {"lead": 0.0}
    for line in Path(script_path).read_text(encoding="utf-8").splitlines():
        if SCENE_RE.match(line):
            break
        if line.startswith("LEAD:"):
            o["lead"] = float(line[5:])
    return o


def parse(script_path):
    sentences, scene, n = [], None, 0
    for line in Path(script_path).read_text(encoding="utf-8").splitlines():
        m = SCENE_RE.match(line)
        if m:
            scene, n = m.group(1), 0
        elif line.startswith("VO:"):
            n += 1
            sentences.append({"id": f"{scene}-{n}", "scene": scene, "vo": line[3:].strip(), "ko": None})
        elif line.startswith("KO:"):
            if not sentences or sentences[-1]["ko"] is not None:
                sys.exit(f"KO without VO: {line}")
            sentences[-1]["ko"] = [s.strip() for s in line[3:].split(" / ")]
        elif line.startswith("HOLD:"):
            if not sentences or sentences[-1]["scene"] != scene:
                sys.exit(f"HOLD before any VO in {scene}")
            sentences[-1]["hold"] = float(line[5:])
    missing = [s["id"] for s in sentences if not s["ko"]]
    if missing:
        sys.exit(f"VO without KO: {missing}")
    return sentences


def extract(ep):
    sentences = parse(ep / "script.md")
    out = ep / "audio" / "vo.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps([{"id": s["id"], "text": s["vo"]} for s in sentences], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{out}: {len(sentences)} sentences")


def durations(manifest):
    data = json.loads(manifest.read_text(encoding="utf-8"))
    items = data.get("files", data) if isinstance(data, dict) else data
    return {Path(i["file"]).stem: float(i["seconds"]) for i in items}


def build(ep):
    sentences = parse(ep / "script.md")
    lead = options(ep / "script.md")["lead"]
    lengths = durations(ep / "audio" / "manifest.json")
    t, cues, scenes = lead, [], []
    for i, s in enumerate(sentences):
        if s["id"] not in lengths:
            sys.exit(f"no audio for {s['id']}")
        if i:
            t += GAP
        if not scenes or scenes[-1]["id"] != s["scene"]:
            if scenes:
                scenes[-1]["end"] = round(t, 3)
            scenes.append({"id": s["scene"], "start": 0.0 if not scenes else round(t, 3)})  # 첫 장면은 리드인부터
        d = lengths[s["id"]]
        cues.append({"id": s["id"], "scene": s["scene"], "start": round(t, 3), "end": round(t + d, 3), "en": s["vo"], "ko": s["ko"]})
        t += d + s.get("hold", 0.0)
    scenes[-1]["end"] = round(t, 3)
    out = ep / "subtitles.json"
    data = {"total": round(t, 3), "gap": GAP, "lead": lead, "audio_total": round(sum(lengths[s["id"]] for s in sentences), 3), "scenes": scenes, "cues": cues}
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{out}: {len(cues)} cues, total {t:.2f}s")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("extract", "build"):
        sys.exit(__doc__)
    {"extract": extract, "build": build}[sys.argv[1]](Path(sys.argv[2]))
