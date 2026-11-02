# solo inc. 릴스 (코드 애니메이션 샘플)

`code-anime-reels` 방식: 그림은 전부 코드(SVG), 음성은 Gemini TTS(한국어), 자막·렌더는 `pipeline/`.
캐릭터 코드(`characters/me.js`, `moni.js`) v2는 2026-11-02 승인(`characters/sheets/approved-v2.png`).
게시: 렌더한 영상을 `episodes/<id>/out/reel.mp4` 로 커밋하고 대장에 `kind: reel` 로 올린다(아직 Actions 에서 다시 렌더하지 않는다 — 렌더 환경을 Actions 에 붙이면 이 파일은 지운다).

```bash
cd reels
python3 pipeline/subtitles.py extract episodes/<id>
python3 pipeline/tts_gemini.py episodes/<id>          # 문장별 mp3 + manifest.json
python3 pipeline/subtitles.py build episodes/<id>
python3 pipeline/render.py episodes/<id> --stills 0.5,3.0   # 미리보기
python3 pipeline/render.py episodes/<id> --cover-at 10.4    # out/final.mp4(커밋 안 함) + cover.jpg
```
