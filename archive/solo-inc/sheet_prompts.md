# 캐릭터 시트 프롬프트

- 각 시트는 **1장만** 생성한다. 마음에 안 들면 Claude 에게 결과를 보여 주고 다시 만들지 함께 정한다.
- 비율 3:2(가로). 결과는 `characters/main.png`, `characters/ai.png` 로 올린다.
- 그림 속 글자는 깨지기 쉬우므로 프롬프트의 "no text" 는 지우지 않는다(대사는 합성 단계에서 얹는다).

## main.png — 나 (주인공)
```
Character reference sheet for a Korean Instagram webtoon. Simple clean black line art, flat white fill, a single accent color of warm orange (#FF7A3D) only, no shading, no gradients, plain white background.
Character: a fictional young Korean woman in her early 30s, a solo creator who runs a one-person company with AI. Chin-length straight black bob with blunt bangs, round thin black glasses, small dot eyes with tiny highlights, small simple mouth, curious and slightly tired look. Oversized light gray hoodie with orange drawstrings, dark gray jogger pants, white sneakers, holding an orange mug.
Layout: top row — full-body turnaround: front view, three-quarter view, side view, back view. Bottom row — four head close-ups with expressions: neutral, surprised with wide eyes, frustrated with a sweat drop, proud smile.
Same proportions (about 6 heads tall) and same outfit in every pose. No text, no labels, no logos, no watermark.
```

## ai.png — AI 비서 (2차, 2026-11-02)
1차 결과: 앞모습·표정은 좋았으나 옆모습이 기울어져 깨지고, 선이 마커처럼 거칠어 `main.png` 와 질감이 달랐다.
도구가 스타일 참조 이미지를 받으면 `main.png` 를 스타일 참조로 넣는다.
```
Character reference sheet for a Korean Instagram webtoon, drawn in exactly the same style as the reference main character: clean smooth single-weight black outlines, one confident line per edge, no sketchy or double lines, no marker texture, flat white fill, a single accent color of warm orange (#FF7A3D) only, very light gray only for small shadow areas, no gradients, plain white background.
Character: a small cute AI assistant shaped like a rounded-square retro computer monitor standing on a short stand base. White casing with a black outline, pale cream screen showing a simple face drawn in orange — two round dot eyes and a small straight line mouth. Two tiny round stubby arms attached to the sides of the casing. No legs. It floats slightly above the ground with two or three small curved motion lines under the stand base. About the size of a human head.
Layout: top row — four views of the same character, all standing perfectly upright and level, same size, evenly spaced: front view, three-quarter view, side view (thin profile of the casing with the stand directly underneath, not tilted), back view (plain casing back, stand visible). Bottom row — four front views with different screen-face expressions: confident wide grin, thinking (neutral face with three orange dots floating above the monitor), error (orange X X eyes and flat mouth), happy (^ ^ eyes and a small smile).
Same shape, proportions, arm position and line weight in all eight drawings. No text, no labels, no brand logos, no watermark.
```
