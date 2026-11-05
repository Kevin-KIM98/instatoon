# 캐릭터

캐릭터 시트를 먼저 만들어 얼굴·털색·화풍을 고정한 뒤, 모든 컷 프롬프트가 이 시트를 참조한다.
그림은 **리얼포토**(2026-11-05 결정): 영주가 Higgsfield에서 얼굴 앵커 → 3패널 시트 → 모션 시트 순서로 생성해 올린다(프롬프트 `sheet_prompts.md`). 코드 캐릭터(`reels/characters/bori.js`, `kkae.js`, 선화 스타일)는 리얼포토 시트가 나오면 숏폼 방식과 함께 다시 정한다.

| 캐릭터 | 역할·성격 | 그림 시트 | 코드 | 상태 |
| --- | --- | --- | --- | --- |
| 보리 (강아지) | 크림색 복슬 강아지(말티푸 느낌, 4개월). 해맑고 먹보, 눈치 없음 | `bori-face.png`·`bori-sheet.png`·`bori-motion.png` | `bori.js` | 시안 — 승인 대기 |
| 깨 (고양이) | 검은 턱시도 고양이(1살). 시크하고 계산적, 사실은 보리를 챙긴다 | `kkae-face.png`·`kkae-sheet.png`·`kkae-motion.png` | `kkae.js` | 시안 — 승인 대기 |
| 집사 | 둘의 주인. 손·발·목소리만 나온다(얼굴 없음) | — | — | — |

## 화풍
- 리얼포토 반려동물 사진 느낌: 실제 털 질감, 부드러운 창가 빛, 밝은 회색·실내 배경. 포인트 색 주황(보리 목줄·깨 방울).
- 그림 안에는 글자를 넣지 않는다(대사는 `tools/compose.py` 가 얹는다).

## 고정 외모 (컷 프롬프트에 그대로 붙여 쓴다 — 앵커는 바꾸지 않는다)
- **보리**: Bori, an adorable 4-month-old cream-white fluffy maltipoo-like puppy with a light caramel-tan patch around its RIGHT eye, a small curly tuft on top of the head, floppy ears with caramel tips, big round dark brown eyes, black button nose, thin orange collar with ONE round yellow tag
- **깨**: Kkae, an adorable 1-year-old black-and-white tuxedo cat with a thin white stripe up the nose bridge, a white bow-tie chest bib, white front paws, a taller white sock on the LEFT HIND leg, amber-gold eyes, thin orange collar with ONE round orange bell
- **공통 사진 톤**: photorealistic professional pet photography, real fur texture, soft natural window light, cozy bright home interior, no plastic, no CGI, no cartoon, no text, no logos
