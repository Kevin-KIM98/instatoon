# 캐릭터

캐릭터 시트를 먼저 만들어 얼굴·옷·화풍을 고정한 뒤, 모든 컷 프롬프트가 이 시트를 참조한다.
이미지는 (나) 방식 — 영주가 무료 모델로 생성해 이 폴더에 올린다. 시트 프롬프트는 `sheet_prompts.md`.

| 캐릭터 | 역할 | 시트 파일 | 상태 |
| --- | --- | --- | --- |
| 나 (주인공) | AI 가상 여성 캐릭터. 영주의 분신으로, 노트북 앞에서 실험하고 숫자를 공개하는 1인 창작자 | `main.png` | 확정 (2026-11-02) |
| AI 비서 | 떠다니는 작은 모니터. 말 많고 자신만만, 가끔 틀림 | `ai.png` | 확정 (2026-11-02, 2차 생성본) |

## 화풍 (2026-11-02 결정)
- 심플 라인 + 단색 포인트: 검은 선, 흰 면, 포인트 색 **주황 #FF7A3D** 한 가지만. 명암·그라데이션 없음, 흰 배경.
- 그림 안에는 글자를 넣지 않는다(대사·숫자는 `tools/compose.py` 가 얹는다).
- 실제 회사 로고·브랜드 표시는 넣지 않는다.

## 고정 외모 (컷 프롬프트에 그대로 붙여 쓴다)
- **나**: early-30s Korean woman, cute chubby proportions about 4 heads tall, chin-length straight black bob with blunt bangs, round thin black glasses, small dot eyes, oversized light gray hoodie with orange drawstrings, dark gray joggers, white sneakers, often holding an orange mug
- **AI 비서**: small floating rounded-square retro monitor on a short stand base, white casing with black outline, cream screen showing a simple orange face (two dot eyes, small line mouth), two tiny round stubby arms on both sides (always draw both), no legs, small motion lines below the base, about the size of a human head. 컷에서는 앞 또는 3/4 방향만 쓴다(옆모습은 시트에서 얇게 나옴)
- **공통 화풍**: simple clean smooth single-weight black line art (no sketchy double lines), flat white fill, single accent color warm orange (#FF7A3D), no shading, no gradients, plain white background, no text, no logos
