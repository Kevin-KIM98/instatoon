"""audio/vo.json → 문장별 mp3 + manifest.json (Gemini TTS, 한국어).

사용법: python3 pipeline/tts_gemini.py episodes/<id> [--voice Leda] [--model gemini-2.5-flash-preview-tts]
- 키는 파일·채팅에 쓰지 않는다. 환경변수 GEMINI_API_KEY 가 있으면 쓰고, 없으면 작업 환경 프록시가 넣어 준다.
- 문장마다 앞뒤 무음을 잘라 길이를 그대로 자막 시간으로 쓴다(subtitles.py build).
- 이미 있는 mp3 는 다시 만들지 않는다(--force 로 강제).
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def synth(text, voice, model):
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    key = os.environ.get("GEMINI_API_KEY", "proxy-injected")
    r = subprocess.run(["curl", "-sS", "-m", "120", "-H", f"x-goog-api-key: {key}", "-H", "Content-Type: application/json",
                        "-d", "@-", API.format(model=model)], input=json.dumps(body), capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"TTS request failed: {r.stderr[-500:]}")
    d = json.loads(r.stdout)
    try:
        part = d["candidates"][0]["content"]["parts"][0]["inlineData"]
    except (KeyError, IndexError):
        sys.exit(f"TTS error: {r.stdout[:500]}")
    return base64.b64decode(part["data"])  # s16le 24 kHz mono


def seconds(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return round(float(r.stdout.strip()), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--voice", default="Leda")
    ap.add_argument("--model", default="gemini-2.5-flash-preview-tts")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    audio = Path(a.episode) / "audio"
    items = json.loads((audio / "vo.json").read_text(encoding="utf-8"))
    files = []
    for it in items:
        mp3 = audio / f"{it['id']}.mp3"
        if a.force or not mp3.exists():
            with tempfile.NamedTemporaryFile(suffix=".pcm") as f:
                f.write(synth(it["text"], a.voice, a.model)); f.flush()
                trim = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                        "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse")
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", f.name,
                                "-af", trim, "-ar", "48000", "-b:a", "160k", str(mp3)], check=True)
        files.append({"file": mp3.name, "seconds": seconds(mp3)})
        print(f"{mp3.name}: {files[-1]['seconds']}s  {it['text']}")
    (audio / "manifest.json").write_text(json.dumps({"engine": "gemini-tts", "model": a.model, "voice": a.voice, "files": files},
                                                    ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
