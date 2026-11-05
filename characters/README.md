# 캐릭터

캐릭터 시트를 먼저 만들어 얼굴·털색·화풍을 고정한 뒤, 모든 컷 프롬프트가 이 시트를 참조한다.
인스타툰 그림은 영주가 무료 모델로 생성(시트 프롬프트 `sheet_prompts.md`), 숏폼은 코드 캐릭터(`reels/characters/bori.js`, `kkae.js`)를 쓴다. 둘의 생김새를 맞춘다.

| 캐릭터 | 역할·성격 | 그림 시트 | 코드 | 상태 |
| --- | --- | --- | --- | --- |
| 보리 (강아지) | 크림색 복슬 강아지. 해맑고 먹보, 눈치 없음. 무엇이든 0.1초 만에 달려간다 | `bori.png` | `bori.js` | 시안 — 승인 대기 |
| 깨 (고양이) | 검은 턱시도 고양이. 시크하고 계산적, 사실은 보리를 챙긴다 | `kkae.png` | `kkae.js` | 시안 — 승인 대기 |
| 집사 | 둘의 주인. 손·발·목소리만 나온다(얼굴 없음) | — | — | — |

## 화풍
- 심플 라인 + 단색 포인트: 검은 선, 흰·크림 면, 포인트 **주황 #FF7A3D**(보리 목줄·깨 방울). 명암 최소, 흰 배경.
- 그림 안에는 글자를 넣지 않는다(대사는 `tools/compose.py` 가 얹는다).

## 고정 외모 (컷 프롬프트에 그대로 붙여 쓴다)
- **보리**: a small fluffy cream-white puppy, chubby round body, big round head with a little curly tuft on top, floppy light-tan ears, a light-tan patch around its right eye, small black dot eyes with white highlights, black round nose, pink blush, orange collar with a small yellow round tag, fluffy tail
- **깨**: a small black tuxedo cat, white muzzle, white chest and white paws, pointed ears, big amber eyes usually half-lidded and unimpressed, tiny pink nose, white whiskers, thin orange collar with a small orange bell, long curled tail
- **공통 화풍**: Korean Instagram webtoon, simple clean smooth single-weight black line art, flat colors, single accent color warm orange (#FF7A3D), very light gray only for small shadows, no gradients, plain white background, no text, no logos
