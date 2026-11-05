# 캐릭터

캐릭터 시트를 먼저 만들어 얼굴·털색·화풍을 고정한 뒤, 모든 컷 프롬프트가 이 시트를 참조한다.
그림은 **리얼포토**(2026-11-05 결정): 영주가 Higgsfield에서 얼굴 앵커 → 3패널 시트 → 모션 시트 순서로 생성해 올린다(프롬프트 `sheet_prompts.md`). 코드 캐릭터(`reels/characters/bori.js`, `kkae.js`, 선화 스타일)는 리얼포토 시트가 나오면 숏폼 방식과 함께 다시 정한다.

| 캐릭터 | 역할·성격 | 그림 시트 | 코드 | 상태 |
| --- | --- | --- | --- | --- |
| 보리 (강아지) | 크림색 포메라니안 아기(곰돌이컷). 해맑고 먹보, 눈치 없음 | `bori-face.png`·`bori-sheet.png`·`bori-motion.png` | `bori.js` | 얼굴·3패널·모션 확정(2026-11-05) |
| 버터 (고양이) | 골든 브리티시숏헤어 아기 고양이(5개월). 시크하고 계산적, 사실은 보리를 챙긴다 | `butter-face.png`·`butter-sheet.png`·`butter-motion.png` | `kkae.js` | 얼굴·3패널·모션 확정(2026-11-05) |
| 보리+버터 관계 시트 | `duo.png` (확정 2026-11-05) | — | — | — |
| 집사 | 둘의 주인. 손·발·목소리만 나온다(얼굴 없음) | — | — | — |

## 화풍
- 리얼포토, 폰으로 찍은 생활 사진 느낌(인기 펫 릴스 참고 2026-11-05): 집 바닥·베이지 러그·연한 나무 바닥, 창가 자연광, 위에서 내려다보는 클로즈업, 큰 머리·큰 눈. 포인트 색 주황(보리 목줄·버터 방울).
- 그림 안에는 글자를 넣지 않는다(대사는 `tools/compose.py` 가 얹는다).

## 고정 외모 (컷 프롬프트에 그대로 붙여 쓴다 — 앵커는 바꾸지 않는다)
- **보리**: Bori, an adorable cream-white Pomeranian puppy with a round teddy-bear haircut, a perfectly round fluffy cotton-ball face, tiny rounded ears half hidden in fluff, small dark round eyes, black button nose, the tip of a tiny pink tongue always peeking out, ear tips a slightly deeper apricot shade, thin orange collar with ONE round yellow tag
- **버터**: Butter, an adorable 5-month-old golden-shaded British Shorthair kitten, plush golden-cream coat with grey-tipped shading on the back, very round face with chubby cheeks, huge round dark glossy eyes, pale pink ears, a faint darker "M" stripe on the forehead, white chin and chest bib, white sock on the RIGHT front paw only (on the viewer's left in a frontal view), thin orange collar with ONE tiny orange bell
- **공통 사진 톤**: candid smartphone pet photo, photorealistic real fur, soft natural window daylight, cozy bright Korean apartment with light wood floor and beige mat, shallow depth of field, no studio lighting, no plastic, no CGI, no cartoon, no text, no logos
