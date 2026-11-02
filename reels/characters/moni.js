// AI 비서(떠다니는 모니터) — characters/ai.png 시트를 코드(SVG)로 옮긴 것. 순수 함수.
// 원점 = 받침대 바닥 중앙. 키 ≈ 250. opts: { face, arms: "down"|"up"|"thumb"|"wave"|"scratch", x, y, scale, bob(0~1 위상) }
// face: neutral | grin | think | error | happy
(function (root) {
  const COLORS = { line: "#1E1E1E", casing: "#FFFFFF", casingShade: "#E6E6EA", screen: "#FFF4D8", face: "#FF7A3D" };
  const L = COLORS.line, F = COLORS.face;
  const FACES = ["neutral", "grin", "think", "error", "happy"];

  function face(kind, talk) {
    let s = "";
    const ey = -170;
    if (kind === "error") s += `<path d="M-58 ${ey - 16} l28 28 m0 -28 l-28 28 M30 ${ey - 16} l28 28 m0 -28 l-28 28" stroke="${F}" stroke-width="10" stroke-linecap="round"/>`;
    else if (kind === "happy") s += `<path d="M-60 ${ey + 6} l16 -16 l16 16 M28 ${ey + 6} l16 -16 l16 16" fill="none" stroke="${F}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>`;
    else s += `<circle cx="-44" cy="${ey}" r="13" fill="${F}"/><circle cx="44" cy="${ey}" r="13" fill="${F}"/>`;
    const my = -128;
    if (talk === 1) s += `<ellipse cx="0" cy="${my}" rx="16" ry="9" fill="${F}"/>`;
    else if (talk === 2) s += `<ellipse cx="0" cy="${my + 2}" rx="20" ry="15" fill="${F}"/>`;
    else if (kind === "grin") s += `<path d="M-50 ${my - 10} q50 46 100 0" fill="none" stroke="${F}" stroke-width="10" stroke-linecap="round"/>`;
    else if (kind === "happy") s += `<path d="M-26 ${my - 6} q26 26 52 0" fill="none" stroke="${F}" stroke-width="10" stroke-linecap="round"/>`;
    else s += `<line x1="-22" y1="${my}" x2="22" y2="${my}" stroke="${F}" stroke-width="10" stroke-linecap="round"/>`;
    return s;
  }

  const ARMS = { down: [[-136, -92], [136, -92]], up: [[-160, -240], [160, -240]], thumb: [[-136, -92], [162, -196]],
    wave: [[-136, -92], [166, -226]], scratch: [[-136, -92], [132, -250]] };
  // 짧고 통통한 팔(시트처럼 작은 동그란 손): 외곽선 굵은 선 위에 흰 선
  const hand = (sx, sy, hx, hy) =>
    `<line x1="${sx}" y1="${sy}" x2="${hx}" y2="${hy}" stroke="${L}" stroke-width="34" stroke-linecap="round"/>` +
    `<line x1="${sx}" y1="${sy}" x2="${hx}" y2="${hy}" stroke="${COLORS.casing}" stroke-width="22" stroke-linecap="round"/>`;

  function svg(o = {}) {
    const x = o.x || 0, y = (o.y || 0) + (o.bob === undefined ? 0 : Math.sin(o.bob * Math.PI * 2) * 10), sc = o.scale || 1;
    const [al, ar] = ARMS[o.arms || "down"] || ARMS.down;
    let s = "";
    // 떠 있는 움직임 선
    s += `<path d="M-60 24 q-12 8 -24 4 M0 30 q0 6 0 10 M60 24 q12 8 24 4" fill="none" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    // 받침대(가는 목 + 납작한 발판)
    s += `<path d="M-20 -64 L-26 -14 L26 -14 L20 -64 Z" fill="${COLORS.casingShade}" stroke="${L}" stroke-width="6" stroke-linejoin="round"/>`;
    s += `<rect x="-78" y="-18" width="156" height="20" rx="10" fill="${COLORS.casing}" stroke="${L}" stroke-width="6"/>`;
    // 팔(케이스 뒤)
    s += hand(-116, -120, al[0], al[1]) + hand(116, -120, ar[0], ar[1]);
    // 케이스 뒤 두께(레트로 모니터 느낌)
    s += `<rect x="-104" y="-254" width="244" height="190" rx="40" fill="${COLORS.casingShade}" stroke="${L}" stroke-width="6"/>`;
    // 케이스 + 화면
    s += `<rect x="-122" y="-262" width="244" height="200" rx="40" fill="${COLORS.casing}" stroke="${L}" stroke-width="8"/>`;
    s += `<rect x="-94" y="-236" width="188" height="148" rx="22" fill="${COLORS.screen}" stroke="${L}" stroke-width="6"/>`;
    s += face(o.face || "neutral", o.talk || 0);
    if (o.face === "think") for (let i = 0; i < 3; i++) s += `<circle cx="${-40 + i * 40}" cy="-300" r="12" fill="${F}"/>`;
    return `<g transform="translate(${x} ${y}) scale(${sc})">${s}</g>`;
  }

  root.Moni = { svg, COLORS, FACES, ARMS: Object.keys(ARMS), HEIGHT: 250 };
})(typeof window !== "undefined" ? window : globalThis);
