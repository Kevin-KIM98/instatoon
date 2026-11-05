// 깨(고양이) — 검은 턱시도 고양이(입가·가슴·발끝 흰색), 호박색 눈, 주황 방울. 앉은 정면 자세가 기본. 순수 함수.
// 원점 = 엉덩이 아래 바닥 중앙, 키 ≈ 320. opts: { expression, mouth(null|0|1|2), tail(0~1 위상), paw: "down"|"up"|"swipe", x, y, scale, flip }
(function (root) {
  const COLORS = { line: "#1E1E1E", fur: "#2C2C30", furHi: "#45454B", white: "#FFFFFF", eye: "#FFB547", pupil: "#1E1E1E",
    earIn: "#5A5A62", bell: "#FF7A3D", nose: "#FF9AA8" };
  const L = COLORS.line;
  const EXPRESSIONS = ["neutral", "smug", "surprised", "angry", "sleepy", "happy"];

  const eyes = (ex) => [[-44, -212], [44, -212]].map(([x, y]) => {
    if (ex === "happy") return `<path d="M${x - 15} ${y + 6} q15 -18 30 0" fill="none" stroke="${COLORS.white}" stroke-width="7" stroke-linecap="round"/>`;
    if (ex === "sleepy") return `<path d="M${x - 15} ${y} q15 10 30 0" fill="none" stroke="${COLORS.white}" stroke-width="6" stroke-linecap="round"/>`;
    const ry = ex === "surprised" ? 22 : 18;
    let s = `<ellipse cx="${x}" cy="${y}" rx="20" ry="${ry}" fill="${COLORS.eye}" stroke="${L}" stroke-width="5"/>`;
    const pw = ex === "surprised" ? 11 : ex === "angry" ? 4 : 6;
    s += `<ellipse cx="${x}" cy="${y}" rx="${pw}" ry="${ry - 4}" fill="${COLORS.pupil}"/><circle cx="${x + 6}" cy="${y - 8}" r="4" fill="#FFF"/>`;
    // 반쯤 감긴 눈꺼풀(시크/화남)
    if (ex === "smug" || ex === "angry" || ex === "neutral") {
      const k = ex === "smug" ? 12 : ex === "angry" ? 10 : 5;
      const tilt = ex === "angry" ? (x < 0 ? -9 : 9) : 0;
      s += `<path d="M${x - 24} ${y - ry - 2} L${x + 24} ${y - ry - 2} L${x + 24} ${y - ry + k + 4 - tilt} Q${x} ${y - ry + k + 8} ${x - 24} ${y - ry + k + 4 + tilt} Z" fill="${COLORS.fur}"/>` +
        `<path d="M${x - 22} ${y - ry + k + 4 + tilt} Q${x} ${y - ry + k + 8} ${x + 22} ${y - ry + k + 4 - tilt}" fill="none" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    }
    return s;
  }).join("");

  const mouth = (ex, m) => {
    let s = `<path d="M-9 -180 L9 -180 L0 -170 Z" fill="${COLORS.nose}" stroke="${L}" stroke-width="3" stroke-linejoin="round"/>`;
    const y = -168;
    if (m === 2) return s + `<path d="M-16 ${y} q16 28 32 0 z" fill="#B2475A" stroke="${L}" stroke-width="4"/>`;
    if (m === 1 || ex === "surprised") return s + `<ellipse cx="0" cy="${y + 8}" rx="9" ry="9" fill="#B2475A" stroke="${L}" stroke-width="4"/>`;
    if (ex === "angry") return s + `<path d="M-18 ${y + 4} l8 -6 l10 6 l10 -6 l8 6" fill="none" stroke="${L}" stroke-width="4" stroke-linejoin="round"/>`;
    if (ex === "smug") return s + `<path d="M-18 ${y} q9 8 18 0 q9 4 18 -6" fill="none" stroke="${L}" stroke-width="4" stroke-linecap="round"/>`;
    return s + `<path d="M-18 ${y} q9 9 18 0 q9 9 18 0" fill="none" stroke="${L}" stroke-width="4" stroke-linecap="round"/>`;
  };

  function svg(o = {}) {
    const ex = o.expression || "neutral", m = o.mouth === undefined ? null : o.mouth;
    const sway = Math.sin((o.tail || 0) * Math.PI * 2) * 14;
    const x = o.x || 0, y = o.y || 0, sc = o.scale || 1, fl = o.flip ? -1 : 1;
    let s = "";
    // 꼬리(몸 뒤, 끝이 말림)
    s += `<g transform="rotate(${sway} 80 -30)"><path d="M70 -20 Q170 -10 150 -120 Q140 -170 110 -160 Q100 -150 118 -132 Q130 -60 70 -52 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/></g>`;
    // 몸
    s += `<path d="M-88 0 Q-110 -60 -80 -130 L80 -130 Q110 -60 88 0 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="8" stroke-linejoin="round"/>`;
    // 흰 가슴(턱시도)
    s += `<path d="M-40 -130 Q-50 -60 0 -40 Q50 -60 40 -130 Z" fill="${COLORS.white}" stroke="${L}" stroke-width="5"/>`;
    // 앞발(흰 양말)
    s += `<ellipse cx="-36" cy="-8" rx="24" ry="16" fill="${COLORS.white}" stroke="${L}" stroke-width="6"/>`;
    const pawUp = o.paw === "up" || o.paw === "swipe";
    if (!pawUp) s += `<ellipse cx="36" cy="-8" rx="24" ry="16" fill="${COLORS.white}" stroke="${L}" stroke-width="6"/>`;
    // 목걸이 방울
    s += `<path d="M-62 -130 Q0 -112 62 -130" fill="none" stroke="${COLORS.bell}" stroke-width="10" stroke-linecap="round"/>`;
    s += `<circle cx="0" cy="-108" r="13" fill="${COLORS.bell}" stroke="${L}" stroke-width="5"/><line x1="-6" y1="-104" x2="6" y2="-104" stroke="${L}" stroke-width="3"/>`;
    // 뾰족 귀
    s += `<path d="M-100 -230 L-96 -330 L-30 -290 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/><path d="M-88 -262 L-86 -310 L-52 -290 Z" fill="${COLORS.earIn}"/>`;
    s += `<path d="M100 -230 L96 -330 L30 -290 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/><path d="M88 -262 L86 -310 L52 -290 Z" fill="${COLORS.earIn}"/>`;
    // 머리
    s += `<path d="M-108 -210 Q-112 -300 0 -304 Q112 -300 108 -210 Q104 -140 0 -136 Q-104 -140 -108 -210 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="8" stroke-linejoin="round"/>`;
    // 흰 입가
    s += `<path d="M-42 -176 Q-44 -142 0 -140 Q44 -142 42 -176 Q22 -194 0 -184 Q-22 -194 -42 -176 Z" fill="${COLORS.white}"/>`;
    // 수염
    s += `<path d="M-60 -170 l-50 -8 M-60 -160 l-48 6 M60 -170 l50 -8 M60 -160 l48 6" stroke="${COLORS.white}" stroke-width="3" stroke-linecap="round"/>`;
    s += eyes(ex) + mouth(ex, m);
    if (pawUp) {   // 들어 올린 오른 앞발(머리 앞, 흰 양말)
      const a = o.paw === "swipe" ? -18 + 36 * Math.sin((o.tail || 0) * Math.PI * 2) : 0;
      s += `<g transform="rotate(${a} 84 -110)"><path d="M70 -104 Q64 -180 104 -222 Q132 -218 126 -188 Q112 -150 108 -102 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/>` +
        `<ellipse cx="114" cy="-214" rx="18" ry="14" fill="${COLORS.white}" stroke="${L}" stroke-width="5"/></g>`;
    }
    if (ex === "angry") s += `<path d="M70 -300 l14 -14 m-4 18 l18 -4" stroke="${COLORS.bell}" stroke-width="6" stroke-linecap="round"/>`;
    return `<g transform="translate(${x} ${y}) scale(${sc * fl} ${sc})">${s}</g>`;
  }
  const shadow = (o = {}) => `<ellipse cx="${o.x || 0}" cy="${(o.y || 0) + 4}" rx="${110 * (o.scale || 1)}" ry="${15 * (o.scale || 1)}" fill="#000" opacity="0.10"/>`;
  root.Kkae = { svg, shadow, COLORS, EXPRESSIONS, HEIGHT: 320 };
})(typeof window !== "undefined" ? window : globalThis);
