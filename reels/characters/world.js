// solo inc. 장면 도우미 — 시간 함수·카메라·글자·배경·소품. 모든 그림은 t 와 인자만으로 결정된다(시계·난수 금지).
// 화풍: 검은 선 + 흰 면 + 포인트 주황 한 색(#FF7A3D), 명암 최소.
(function (root) {
  const P = {
    line: "#1E1E1E", paper: "#FFFFFF", bg: "#FAF8F4", bgWarm: "#FFF1E6", bgCool: "#F1F2F4",
    accent: "#FF7A3D", accentSoft: "#FFD9C4", gray: "#D9D9D9", grayDark: "#9A9AA0", floor: "#ECE8E1",
  };
  const W = {};
  W.P = P;
  W.clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  W.lerp = (a, b, k) => a + (b - a) * k;
  W.seg = (t, a, b) => W.clamp((t - a) / (b - a));
  W.easeOut = (k) => 1 - Math.pow(1 - k, 3);
  W.easeIn = (k) => k * k * k;
  W.easeInOut = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
  W.pop = (k) => (k <= 0 ? 0 : k >= 1 ? 1 : 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2));

  // 호스트(pipeline/host.html)가 넣는 값
  W.ctx = () => Object.assign({ mouth: 0, dur: 3, cues: [] }, root.CTX || {});
  W.lip = (fallback = null) => { const m = W.ctx().mouth; return m > 0 ? m : fallback; };
  W.cueStart = (i, dflt) => { const c = W.ctx().cues[i]; return c ? c.start : dflt; };

  W.stage = (svg) => { document.getElementById("stage").innerHTML = svg; };
  W.camera = (inner, zoom = 1, cx = 540, cy = 960, dx = 0, dy = 0) =>
    `<g transform="translate(${cx + dx} ${cy + dy}) scale(${zoom}) translate(${-cx} ${-cy})">${inner}</g>`;
  W.shake = (t, t0, amp = 14, len = 0.35) => (t < t0 || t > t0 + len ? 0 : Math.sin((t - t0) * 80) * amp * (1 - (t - t0) / len));
  W.text = (x, y, str, size, fill = P.paper, o = {}) =>
    `<text x="${x}" y="${y}" font-family="Pretendard" font-weight="800" font-size="${size}" fill="${fill}" text-anchor="${o.anchor || "middle"}" ` +
    `stroke="${o.stroke || P.line}" stroke-width="${o.sw === undefined ? size * 0.16 : o.sw}" paint-order="stroke" stroke-linejoin="round" ` +
    `${o.opacity !== undefined ? `opacity="${o.opacity}"` : ""} ${o.transform ? `transform="${o.transform}"` : ""}>${str}</text>`;
  W.flash = (o) => (o > 0 ? `<rect width="1080" height="1920" fill="#FFFFFF" opacity="${o.toFixed(3)}"/>` : "");

  // 배경: 방(벽 + 바닥 + 창틀 선). tone = bg | bgWarm | bgCool
  W.room = (tone = "bg", o = {}) => {
    const wx = o.windowX === undefined ? 150 : o.windowX;
    let s = `<rect width="1080" height="1920" fill="${P[tone]}"/>`;
    s += `<rect x="0" y="1160" width="1080" height="760" fill="${P.floor}"/>`;
    s += `<line x1="0" y1="1160" x2="1080" y2="1160" stroke="${P.line}" stroke-width="5"/>`;
    if (wx !== null) {
      s += `<rect x="${wx}" y="420" width="260" height="320" rx="14" fill="${P.paper}" stroke="${P.line}" stroke-width="6"/>`;
      s += `<line x1="${wx + 130}" y1="420" x2="${wx + 130}" y2="740" stroke="${P.line}" stroke-width="5"/>`;
      s += `<line x1="${wx}" y1="580" x2="${wx + 260}" y2="580" stroke="${P.line}" stroke-width="5"/>`;
    }
    // 아래쪽(y 1400~1536)이 비지 않게 러그
    s += `<ellipse cx="520" cy="1470" rx="400" ry="70" fill="${P.accentSoft}" stroke="${P.line}" stroke-width="5"/>`;
    return s;
  };

  // 브라우저 창 하나(글자 없이 도형만). k = 등장 0~1
  W.browser = (x, y, w, h, k = 1, icon = 0) => {
    if (k <= 0) return "";
    const s = W.pop(k);
    let g = `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="12" fill="${P.paper}" stroke="${P.line}" stroke-width="6"/>`;
    g += `<line x1="${-w / 2}" y1="${-h / 2 + 34}" x2="${w / 2}" y2="${-h / 2 + 34}" stroke="${P.line}" stroke-width="5"/>`;
    for (let i = 0; i < 3; i++) g += `<circle cx="${-w / 2 + 24 + i * 22}" cy="${-h / 2 + 17}" r="6" fill="${i === 0 ? P.accent : P.paper}" stroke="${P.line}" stroke-width="3"/>`;
    const iy = 18;
    if (icon === 0) g += `<circle cx="${-w / 4}" cy="${iy}" r="${h / 5}" fill="${P.accentSoft}" stroke="${P.line}" stroke-width="5"/>`;
    if (icon === 1) g += `<rect x="${-w / 4 - h / 5}" y="${iy - h / 5}" width="${h / 2.5}" height="${h / 2.5}" rx="8" fill="${P.gray}" stroke="${P.line}" stroke-width="5"/>`;
    if (icon === 2) g += `<path d="M${-w / 4 - 30} ${iy + 20} l30 -40 l30 40 z" fill="${P.accentSoft}" stroke="${P.line}" stroke-width="5" stroke-linejoin="round"/>`;
    for (let i = 0; i < 3; i++) g += `<line x1="${0}" y1="${iy - 24 + i * 24}" x2="${w / 2 - 30 - i * 30}" y2="${iy - 24 + i * 24}" stroke="${P.grayDark}" stroke-width="8" stroke-linecap="round"/>`;
    return `<g transform="translate(${x} ${y}) scale(${s.toFixed(3)})">${g}</g>`;
  };

  // 이름 카드(빈 카드 + 줄). mark: null | "x" | "check"
  W.card = (x, y, rot, k = 1, mark = null, markK = 1) => {
    if (k <= 0) return "";
    let g = `<rect x="-90" y="-60" width="180" height="120" rx="12" fill="${P.paper}" stroke="${P.line}" stroke-width="6"/>`;
    g += `<line x1="-55" y1="-15" x2="55" y2="-15" stroke="${P.grayDark}" stroke-width="10" stroke-linecap="round"/>`;
    g += `<line x1="-55" y1="20" x2="25" y2="20" stroke="${P.grayDark}" stroke-width="10" stroke-linecap="round"/>`;
    if (mark === "x" && markK > 0) {
      const m = W.pop(markK);
      g += `<g transform="scale(${m.toFixed(3)})"><path d="M-55 -45 L55 45 M55 -45 L-55 45" stroke="${P.accent}" stroke-width="18" stroke-linecap="round"/></g>`;
    }
    if (mark === "check" && markK > 0) {
      const m = W.pop(markK);
      g += `<g transform="scale(${m.toFixed(3)})"><path d="M-50 0 L-12 38 L58 -42" fill="none" stroke="${P.accent}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/></g>`;
    }
    return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${W.pop(k).toFixed(3)})">${g}</g>`;
  };

  // 큰 폰(화면에 아이콘). icon: "x" | null
  W.bigPhone = (x, y, s, k, icon = "x") => {
    if (k <= 0) return "";
    let g = `<rect x="-120" y="-210" width="240" height="420" rx="40" fill="${P.line}"/>`;
    g += `<rect x="-104" y="-180" width="208" height="360" rx="24" fill="${P.paper}"/>`;
    if (icon === "x") g += `<path d="M-62 -62 L62 62 M62 -62 L-62 62" stroke="${P.accent}" stroke-width="30" stroke-linecap="round"/>`;
    return `<g transform="translate(${x} ${y}) scale(${(s * W.pop(k)).toFixed(3)})">${g}</g>`;
  };

  W.vignette = () => `<defs><radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.7" stop-color="#000" stop-opacity="0"/>` +
    `<stop offset="1" stop-color="#000" stop-opacity="0.10"/></radialGradient></defs><rect width="1080" height="1920" fill="url(#vg)"/>`;

  root.W = W;
})(typeof window !== "undefined" ? window : globalThis);
