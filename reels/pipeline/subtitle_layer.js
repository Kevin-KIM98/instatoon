// 자막 레이어 — subtitles.json을 받아 전역 시각 t의 자막을 그린다. 작업지시서 5장.
// 한글: Pretendard Bold 56px, 흰 글자 + 검은 외곽선 6px, 화면 높이 62~72% 안.
// 영어 줄(show_english_line_in_subtitle): 한글 위 36px.
(function (root) {
  const STYLE = { ko: 56, en: 36, koLine: 70, enY: 1222, koY: 1292, cx: 470, outline: 6 };

  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  // 각 자막은 다음 자막 시작까지 유지한다(문장 사이 0.15초 깜빡임 방지).
  function cueAt(subs, t) {
    const cues = subs.cues;
    for (let i = cues.length - 1; i >= 0; i--) if (t >= cues[i].start) return cues[i];
    return null;
  }

  function line(y, text, size, sw) {
    return `<text x="${STYLE.cx}" y="${y}" font-family="Pretendard" font-weight="700" font-size="${size}" fill="#FFFFFF" text-anchor="middle" ` +
      `stroke="#000000" stroke-width="${sw * 2}" stroke-linejoin="round" paint-order="stroke">${esc(text)}</text>`;
  }

  function svg(subs, t, showEnglish) {
    const c = cueAt(subs, t);
    if (!c) return "";
    let s = showEnglish ? line(STYLE.enY, c.en, STYLE.en, 4) : "";
    c.ko.forEach((k, i) => { s += line(STYLE.koY + i * STYLE.koLine, k, STYLE.ko, STYLE.outline); });
    return s;
  }

  // 회차·제목 띠: 훅 장면 위에 처음 2.6초만 겹친다(별도 타이틀 화면을 두면 2초 훅이 늦어지므로).
  // episode.json {"season": 1, "number": 1, "title": "..."} 이 있을 때만(season 없으면 1). 화면 속 글자라 영어(channel.yaml on_screen_text_language).
  const TITLE = { y: 212, cx: 470, show: 2.6, fadeIn: 0.25, fadeOut: 0.35 };
  function title(meta, t) {
    if (!meta || !meta.title || t > TITLE.show) return "";
    const a = Math.min(1, t / TITLE.fadeIn, (TITLE.show - t) / TITLE.fadeOut);
    const dy = (1 - Math.min(1, t / TITLE.fadeIn)) * -16;
    const ep = `${meta.brand || "solo inc."} · EP.${meta.number}`;
    const pw = 48 + [...ep].reduce((w, ch) => w + (ch.charCodeAt(0) > 0x2fff ? 36 : 21), 0);
    return `<g opacity="${Math.max(0, a).toFixed(3)}" transform="translate(0 ${dy.toFixed(1)})">` +
      `<rect x="${TITLE.cx - pw / 2}" y="${TITLE.y - 50}" width="${pw}" height="58" rx="29" fill="#FF7A3D" stroke="#1E1E1E" stroke-width="5"/>` +
      `<text x="${TITLE.cx}" y="${TITLE.y - 8}" font-family="Pretendard" font-weight="800" font-size="36" fill="#FFFFFF" text-anchor="middle">${esc(ep)}</text>` +
      `<text x="${TITLE.cx}" y="${TITLE.y + 66}" font-family="Pretendard" font-weight="800" font-size="52" fill="#FFFFFF" text-anchor="middle" ` +
      `stroke="#1E1E1E" stroke-width="12" stroke-linejoin="round" paint-order="stroke">${esc(meta.title)}</text></g>`;
  }

  // 다음 편 예고 띠: episode.json 에 "next": "<다음 편 영어 제목>" 이 있을 때만, 영상 끝 1.0초(+끝 여유) 동안 제목 띠 자리에
  // `NEXT · EP.N+1` + 제목을 띄운다(2026-10-30 1화 분석 → 매일 연재 팔로우 유도). 마지막 문장에 HOLD: 1.0 을 두어 말과 겹치지 않게 한다.
  const NEXT = { show: 1.0, fadeIn: 0.25 };
  function next(meta, t, total) {
    if (!meta || !meta.next || total - t > NEXT.show) return "";
    const a = Math.min(1, (NEXT.show - (total - t)) / NEXT.fadeIn);
    const dy = (1 - a) * -16;
    const ep = `다음 편 · EP.${(meta.number || 0) + 1}`;
    const pw = 48 + [...ep].reduce((w, ch) => w + (ch.charCodeAt(0) > 0x2fff ? 36 : 21), 0);
    return `<g opacity="${Math.max(0, a).toFixed(3)}" transform="translate(0 ${dy.toFixed(1)})">` +
      `<rect x="${TITLE.cx - pw / 2}" y="${TITLE.y - 50}" width="${pw}" height="58" rx="29" fill="#FF7A3D" stroke="#1E1E1E" stroke-width="5"/>` +
      `<text x="${TITLE.cx}" y="${TITLE.y - 8}" font-family="Pretendard" font-weight="800" font-size="36" fill="#FFFFFF" text-anchor="middle">${esc(ep)}</text>` +
      `<text x="${TITLE.cx}" y="${TITLE.y + 66}" font-family="Pretendard" font-weight="800" font-size="52" fill="#FFFFFF" text-anchor="middle" ` +
      `stroke="#1E1E1E" stroke-width="12" stroke-linejoin="round" paint-order="stroke">${esc(meta.next)}</text></g>`;
  }

  root.SubtitleLayer = { svg, cueAt, title, next, STYLE, TITLE, NEXT };
})(typeof window !== "undefined" ? window : globalThis);
