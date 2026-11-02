# solo inc. 릴스 (코드 애니메이션 샘플)

`code-anime-reels` 방식: 그림은 전부 코드(SVG), 음성은 Gemini TTS(한국어), 자막·렌더는 `pipeline/`.
아직 **샘플 단계** — 게시·예약 작업에 연결하지 않았다. 캐릭터 코드(`characters/me.js`, `moni.js`)는 시안이며 승인 전이다.

```bash
cd reels
python3 pipeline/subtitles.py extract episodes/<id>
python3 pipeline/tts_gemini.py episodes/<id>          # 문장별 mp3 + manifest.json
python3 pipeline/subtitles.py build episodes/<id>
python3 pipeline/render.py episodes/<id> --stills 0.5,3.0   # 미리보기
python3 pipeline/render.py episodes/<id> --cover-at 10.4    # out/final.mp4(커밋 안 함) + cover.jpg
```
