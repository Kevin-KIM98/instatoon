// 나(주인공) — characters/main.png 시트를 코드(SVG)로 옮긴 것. 순수 함수: 같은 opts → 같은 SVG.
// 원점 = 두 발 사이 바닥, 위가 -y, 키 ≈ 470(약 4등신). x, y = 화면의 발 위치, scale = 크기.
// opts: { expression, mouth(null|0|1|2), arms: "down"|"phone"|"mug"|"up"|"scratch"|"wave", x, y, scale, flip, sweat }
(function (root) {
  const COLORS = { line: "#1E1E1E", skin: "#FFFFFF", hair: "#151515", hoodie: "#D9D9D9", hoodieShade: "#C4C4C8",
    string: "#FF7A3D", jogger: "#4A4A50", shoe: "#FFFFFF", blush: "#F2A39A", mug: "#FF7A3D", phone: "#1E1E1E" };
  const L = COLORS.line;
  const EXPRESSIONS = ["neutral", "happy", "surprised", "flat", "worried", "proud"];
  const HEIGHT = 470;

  const eye = (cx, cy, ex) => {
    if (ex === "happy" || ex === "proud") return `<path d="M${cx - 11} ${cy + 4} q11 -14 22 0" fill="none" stroke="${L}" stroke-width="6" stroke-linecap="round"/>`;
    const r = ex === "surprised" ? 12 : 9;
    let s = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${L}"/><circle cx="${cx + 3}" cy="${cy - 3.5}" r="3.2" fill="#FFF"/>`;
    if (ex === "flat") s += `<rect x="${cx - 16}" y="${cy - 16}" width="32" height="13" fill="${COLORS.skin}"/><line x1="${cx - 14}" y1="${cy - 3}" x2="${cx + 14}" y2="${cy - 3}" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    if (ex === "worried") s += `<line x1="${cx - 14}" y1="${cy - 24}" x2="${cx + 12}" y2="${cy - 30 + (cx < 0 ? 8 : -2)}" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    return s;
  };

  const mouthShape = (ex, m) => {
    const y = -258;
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
    // 다리(조거, 밑단 고무줄) + 신발
    s += `<path d="M-66 -96 L-62 -26 L-8 -26 L-4 -96 Z" fill="${COLORS.jogger}" stroke="${L}" stroke-width="6" stroke-linejoin="round"/>`;
    s += `<path d="M66 -96 L62 -26 L8 -26 L4 -96 Z" fill="${COLORS.jogger}" stroke="${L}" stroke-width="6" stroke-linejoin="round"/>`;
    s += `<line x1="-60" y1="-40" x2="-10" y2="-40" stroke="${L}" stroke-width="4"/><line x1="60" y1="-40" x2="10" y2="-40" stroke="${L}" stroke-width="4"/>`;
    s += `<rect x="-72" y="-28" width="68" height="30" rx="14" fill="${COLORS.shoe}" stroke="${L}" stroke-width="6"/>`;
    s += `<rect x="4" y="-28" width="68" height="30" rx="14" fill="${COLORS.shoe}" stroke="${L}" stroke-width="6"/>`;
    // 뒷머리(턱선 단발, 끝이 안으로 말림)
    s += `<path d="M-118 -318 Q-122 -446 0 -446 Q122 -446 118 -318 L114 -262 Q108 -240 84 -244 L-84 -244 Q-108 -240 -114 -262 Z" fill="${COLORS.hair}" stroke="${L}" stroke-width="6"/>`;
    // 후드(목 뒤)
    s += `<path d="M-86 -232 Q-100 -262 -64 -262 L64 -262 Q100 -262 86 -232 Z" fill="${COLORS.hoodieShade}" stroke="${L}" stroke-width="6"/>`;
    // 후드티 몸통(오버핏, 아래로 넓어짐) + 캥거루 주머니
    s += `<path d="M-96 -222 Q-126 -160 -124 -88 Q0 -70 124 -88 Q126 -160 96 -222 Q0 -244 -96 -222 Z" fill="${COLORS.hoodie}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/>`;
    s += `<path d="M-64 -100 L-54 -142 L54 -142 L64 -100" fill="none" stroke="${L}" stroke-width="4" stroke-linejoin="round"/>`;
    s += `<line x1="-104" y1="-96" x2="104" y2="-96" stroke="${L}" stroke-width="4"/>`;
    // 후드 칼라 + 주황 끈
    s += `<path d="M-60 -226 Q0 -186 60 -226" fill="none" stroke="${L}" stroke-width="6" stroke-linecap="round"/>`;
    s += `<line x1="-20" y1="-206" x2="-24" y2="-146" stroke="${COLORS.string}" stroke-width="9" stroke-linecap="round"/>`;
    s += `<line x1="20" y1="-206" x2="24" y2="-146" stroke="${COLORS.string}" stroke-width="9" stroke-linecap="round"/>`;
    // 얼굴
    s += `<path d="M-94 -318 Q-96 -232 0 -224 Q96 -232 94 -318 Q92 -398 0 -398 Q-92 -398 -94 -318 Z" fill="${COLORS.skin}" stroke="${L}" stroke-width="6"/>`;
    // 옆머리(볼 옆으로 내려옴) + 귀
    s += `<path d="M-100 -340 L-108 -262 Q-96 -250 -80 -258 L-84 -340 Z" fill="${COLORS.hair}"/>`;
    s += `<path d="M100 -340 L108 -262 Q96 -250 80 -258 L84 -340 Z" fill="${COLORS.hair}"/>`;
    s += `<ellipse cx="-96" cy="-300" rx="13" ry="18" fill="${COLORS.skin}" stroke="${L}" stroke-width="5"/>`;
    s += `<ellipse cx="96" cy="-300" rx="13" ry="18" fill="${COLORS.skin}" stroke="${L}" stroke-width="5"/>`;
    // 앞머리(일자 뱅, 결 두 줄)
    s += `<path d="M-104 -318 Q-112 -428 0 -428 Q112 -428 104 -318 L96 -344 Q0 -350 -96 -344 Z" fill="${COLORS.hair}"/>`;
    s += `<path d="M-30 -420 Q-36 -380 -40 -350 M28 -420 Q34 -380 38 -350" fill="none" stroke="#3A3A3A" stroke-width="4" stroke-linecap="round"/>`;
    // 볼(빗금)
    for (const sx of [-1, 1]) for (let i = 0; i < 3; i++) s += `<line x1="${sx * (48 + i * 9)}" y1="-276" x2="${sx * (44 + i * 9)}" y2="-266" stroke="${COLORS.blush}" stroke-width="4" stroke-linecap="round"/>`;
    // 눈 + 동그란 안경(얇게, 크게)
    s += eye(-40, -304, ex) + eye(40, -304, ex);
    s += `<circle cx="-42" cy="-304" r="35" fill="none" stroke="${L}" stroke-width="4.5"/><circle cx="42" cy="-304" r="35" fill="none" stroke="${L}" stroke-width="4.5"/>`;
    s += `<path d="M-8 -308 Q0 -314 8 -308" fill="none" stroke="${L}" stroke-width="4.5"/>`;
    s += `<line x1="-77" y1="-308" x2="-92" y2="-312" stroke="${L}" stroke-width="4.5"/><line x1="77" y1="-308" x2="92" y2="-312" stroke="${L}" stroke-width="4.5"/>`;
    s += mouthShape(ex, m);
    if (o.sweat) s += `<path d="M-122 -404 q-14 22 0 30 q14 -8 0 -30 z" fill="#BFE3FF" stroke="${L}" stroke-width="4"/>`;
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
