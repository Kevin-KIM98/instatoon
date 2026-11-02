// 나(주인공) — characters/main.png 시트를 코드(SVG)로 옮긴 것. 순수 함수: 같은 opts → 같은 SVG.
// 원점 = 두 발 사이 바닥, 위가 -y, 키 ≈ 470(약 4등신). x, y = 화면의 발 위치, scale = 크기.
// opts: { expression, mouth(null|0|1|2), arms: "down"|"phone"|"mug"|"up"|"scratch"|"wave", x, y, scale, flip, sweat }
(function (root) {
  const COLORS = { line: "#1E1E1E", skin: "#FFFFFF", hair: "#151515", hoodie: "#D9D9D9", hoodieShade: "#C4C4C8",
    string: "#FF7A3D", jogger: "#4A4A50", shoe: "#FFFFFF", blush: "#FFC9B8", mug: "#FF7A3D", phone: "#1E1E1E" };
  const L = COLORS.line;
  const EXPRESSIONS = ["neutral", "happy", "surprised", "flat", "worried", "proud"];
  const HEIGHT = 470;

  const eye = (cx, cy, ex) => {
    if (ex === "happy" || ex === "proud") return `<path d="M${cx - 11} ${cy + 4} q11 -14 22 0" fill="none" stroke="${L}" stroke-width="6" stroke-linecap="round"/>`;
    const r = ex === "surprised" ? 11 : 8;
    let s = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${L}"/><circle cx="${cx + 3}" cy="${cy - 3}" r="2.6" fill="#FFF"/>`;
    if (ex === "flat") s += `<rect x="${cx - 16}" y="${cy - 16}" width="32" height="13" fill="${COLORS.skin}"/><line x1="${cx - 14}" y1="${cy - 3}" x2="${cx + 14}" y2="${cy - 3}" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    if (ex === "worried") s += `<line x1="${cx - 14}" y1="${cy - 24}" x2="${cx + 12}" y2="${cy - 30 + (cx < 0 ? 8 : -2)}" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    return s;
  };

  const mouthShape = (ex, m) => {
    const y = -268;
    if (m === 1) return `<ellipse cx="0" cy="${y}" rx="10" ry="8" fill="#B2475A" stroke="${L}" stroke-width="4"/>`;
    if (m === 2) return `<ellipse cx="0" cy="${y + 2}" rx="13" ry="14" fill="#B2475A" stroke="${L}" stroke-width="4"/>`;
    if (ex === "happy" || ex === "proud") return `<path d="M-16 ${y - 4} q16 18 32 0" fill="none" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    if (ex === "surprised") return `<ellipse cx="0" cy="${y + 2}" rx="11" ry="14" fill="#B2475A" stroke="${L}" stroke-width="4"/>`;
    if (ex === "worried") return `<path d="M-14 ${y + 4} q14 -12 28 0" fill="none" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    return `<line x1="-9" y1="${y}" x2="9" y2="${y}" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
  };

  // 팔: 어깨(±88,-205)에서 소매 + 손. 손 위치를 직접 정한다.
  const HANDS = {
    down: [[-112, -95], [112, -95]], phone: [[-34, -128], [34, -128]], mug: [[-40, -140], [40, -140]],
    up: [[-150, -300], [150, -300]], scratch: [[-112, -95], [128, -372]], wave: [[-112, -95], [160, -290]],
  };
  const arm = (sx, sy, hx, hy) =>
    `<path d="M${sx} ${sy} Q${(sx + hx) / 2 + (hx > sx ? -18 : 18)} ${(sy + hy) / 2 + 20} ${hx} ${hy}" fill="none" stroke="${L}" stroke-width="56" stroke-linecap="round"/>` +
    `<path d="M${sx} ${sy} Q${(sx + hx) / 2 + (hx > sx ? -18 : 18)} ${(sy + hy) / 2 + 20} ${hx} ${hy}" fill="none" stroke="${COLORS.hoodie}" stroke-width="44" stroke-linecap="round"/>` +
    `<circle cx="${hx}" cy="${hy}" r="19" fill="${COLORS.skin}" stroke="${L}" stroke-width="5"/>`;

  function svg(o = {}) {
    const ex = o.expression || "neutral";
    const m = o.mouth === undefined ? null : o.mouth;
    const arms = o.arms || "down";
    const [hl, hr] = HANDS[arms] || HANDS.down;
    const x = o.x || 0, y = o.y || 0, sc = o.scale || 1, fl = o.flip ? -1 : 1;
    let s = "";
    // 다리 + 신발
    s += `<rect x="-62" y="-92" width="56" height="78" rx="22" fill="${COLORS.jogger}" stroke="${L}" stroke-width="6"/>`;
    s += `<rect x="6" y="-92" width="56" height="78" rx="22" fill="${COLORS.jogger}" stroke="${L}" stroke-width="6"/>`;
    s += `<rect x="-70" y="-24" width="66" height="26" rx="13" fill="${COLORS.shoe}" stroke="${L}" stroke-width="6"/>`;
    s += `<rect x="4" y="-24" width="66" height="26" rx="13" fill="${COLORS.shoe}" stroke="${L}" stroke-width="6"/>`;
    // 뒷머리
    s += `<path d="M-120 -320 Q-124 -444 0 -444 Q124 -444 120 -320 L122 -246 Q98 -230 64 -236 L-64 -236 Q-98 -230 -122 -246 Z" fill="${COLORS.hair}" stroke="${L}" stroke-width="6"/>`;
    // 후드티 몸통
    s += `<path d="M-92 -214 Q-120 -150 -112 -84 Q0 -66 112 -84 Q120 -150 92 -214 Q0 -236 -92 -214 Z" fill="${COLORS.hoodie}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/>`;
    s += `<path d="M-60 -130 Q0 -120 60 -130 L56 -96 Q0 -88 -56 -96 Z" fill="${COLORS.hoodieShade}" stroke="${L}" stroke-width="4"/>`;
    // 후드 칼라 + 끈
    s += `<path d="M-60 -222 Q0 -186 60 -222" fill="none" stroke="${L}" stroke-width="6" stroke-linecap="round"/>`;
    s += `<line x1="-20" y1="-206" x2="-24" y2="-150" stroke="${COLORS.string}" stroke-width="9" stroke-linecap="round"/>`;
    s += `<line x1="20" y1="-206" x2="24" y2="-150" stroke="${COLORS.string}" stroke-width="9" stroke-linecap="round"/>`;
    // 얼굴
    s += `<ellipse cx="0" cy="-310" rx="96" ry="88" fill="${COLORS.skin}" stroke="${L}" stroke-width="6"/>`;
    // 앞머리(일자) + 옆머리
    s += `<path d="M-104 -320 Q-110 -420 0 -420 Q110 -420 104 -320 L92 -346 Q0 -352 -92 -346 Z" fill="${COLORS.hair}"/>`;
    s += `<path d="M-104 -330 L-110 -250 Q-96 -244 -86 -256 L-90 -336 Z" fill="${COLORS.hair}"/>`;
    s += `<path d="M104 -330 L110 -250 Q96 -244 86 -256 L90 -336 Z" fill="${COLORS.hair}"/>`;
    // 볼
    s += `<ellipse cx="-58" cy="-282" rx="15" ry="8" fill="${COLORS.blush}"/><ellipse cx="58" cy="-282" rx="15" ry="8" fill="${COLORS.blush}"/>`;
    // 눈 + 동그란 안경
    s += eye(-38, -306, ex) + eye(38, -306, ex);
    s += `<circle cx="-40" cy="-306" r="31" fill="none" stroke="${L}" stroke-width="5"/><circle cx="40" cy="-306" r="31" fill="none" stroke="${L}" stroke-width="5"/>`;
    s += `<path d="M-9 -310 Q0 -316 9 -310" fill="none" stroke="${L}" stroke-width="5"/>`;
    s += mouthShape(ex, m);
    if (o.sweat) s += `<path d="M-120 -400 q-14 22 0 30 q14 -8 0 -30 z" fill="#BFE3FF" stroke="${L}" stroke-width="4"/>`;
    // 소품(손 뒤): 폰·머그
    if (arms === "phone") s += `<rect x="-30" y="-178" width="60" height="96" rx="12" fill="${COLORS.phone}" transform="rotate(-6 0 -130)"/>`;
    if (arms === "mug") s += `<rect x="-38" y="-176" width="76" height="76" rx="10" fill="${COLORS.mug}" stroke="${L}" stroke-width="6"/><path d="M38 -160 q30 4 26 26 q-4 18 -26 16" fill="none" stroke="${L}" stroke-width="8"/>`;
    // 팔
    s += arm(-88, -200, hl[0], hl[1]) + arm(88, -200, hr[0], hr[1]);
    return `<g transform="translate(${x} ${y}) scale(${sc * fl} ${sc})">${s}</g>`;
  }

  const shadow = (o = {}) => `<ellipse cx="${o.x || 0}" cy="${(o.y || 0) + 4}" rx="${110 * (o.scale || 1)}" ry="${16 * (o.scale || 1)}" fill="#000" opacity="0.10"/>`;

  root.Me = root.MainCharacter = { svg, shadow, COLORS, EXPRESSIONS, HEIGHT, ARMS: Object.keys(HANDS) };
})(typeof window !== "undefined" ? window : globalThis);
