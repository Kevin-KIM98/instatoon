# instatoon

한국어 인스타툰·숏폼 자동 제작·게시 저장소. 콘셉트(2026-11-05~): **강아지 보리 · 고양이 버터 일상 개그**. 계정: **작은 이웃들** (@tiny.neighbors, @soloinc.official 에서 변경 예정). 이전 콘셉트 solo inc. 는 `archive/solo-inc/`.

PC 없이 돌아간다.

1. Claude 가 대본(컷별 프롬프트·대사·캡션)을 쓰고, 영주가 폰에서 무료 모델로 컷을 생성해 올리면 말풍선 합성까지 만든다.
2. 영주가 폰에서 보고 승인한다.
3. GitHub Actions 가 매일 정해진 시간에 승인된 편을 인스타그램 캐러셀로 올린다.

작업 규칙과 폴더 설명은 [CLAUDE.md](CLAUDE.md).

## 처음 한 번 설정 (남은 것)
- [x] 인스타 계정 생성 → 프로페셔널(크리에이터) 전환 → Facebook 페이지 연결 (페이지 `Solo inc.`, 앱 `SOLOINC Publisher`, 구성 `soloinc`)
- [x] Meta 개발자 앱에서 페이지 토큰 발급
- [x] 저장소 Settings → Secrets and variables → Actions 에 `IG_ACCESS_TOKEN`, `IG_USER_ID` 등록
- [x] Cloudflare Pages 에 이 저장소 연결(빌드 출력 폴더 `site`) → 주소를 `tools/ig_config.json` 의 `public_base` 에 기록 (`https://soloinc.pages.dev`)
- [x] `tools/ig_queue/check.json` 푸시로 연결 점검 (2026-11-02 통과: soloinc.official, 쿼터 0/100)
