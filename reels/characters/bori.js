// 보리(강아지) — 크림색 복슬 강아지, 축 처진 귀, 주황 목줄. 앉은 정면 자세가 기본. 순수 함수.
// 원점 = 엉덩이 아래 바닥 중앙, 위가 -y, 키 ≈ 330. opts: { expression, mouth(null|0|1|2), wag(0~1 위상), paw: "down"|"up"|"wave", x, y, scale, flip }
(function (root) {
  const COLORS = { line: "#1E1E1E", fur: "#FFF8EC", furShade: "#F1E3CB", ear: "#E6C9A0", nose: "#1E1E1E",
    collar: "#FF7A3D", tag: "#FFD166", tongue: "#FF8FA0", blush: "#FFB3A7" };
  const L = COLORS.line;
  const EXPRESSIONS = ["neutral", "happy", "surprised", "sad", "sleepy", "excited"];

  const eyes = (ex) => {
    const E = [[-46, -214], [46, -214]];
    return E.map(([x, y]) => {
      if (ex === "happy" || ex === "excited") return `<path d="M${x - 13} ${y + 5} q13 -16 26 0" fill="none" stroke="${L}" stroke-width="7" stroke-linecap="round"/>`;
      if (ex === "sleepy") return `<path d="M${x - 13} ${y} q13 10 26 0" fill="none" stroke="${L}" stroke-width="6" stroke-linecap="round"/>`;
      const r = ex === "surprised" ? 15 : 12;
      let s = `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r + 2}" fill="${L}"/><circle cx="${x + 4}" cy="${y - 5}" r="4.5" fill="#FFF"/><circle cx="${x - 4}" cy="${y + 4}" r="2" fill="#FFF"/>`;
      if (ex === "sad") s += `<path d="M${x - 16} ${y - 24} q16 -6 30 4" fill="none" stroke="${L}" stroke-width="5" stroke-linecap="round" transform="${x < 0 ? "" : `scale(-1 1) translate(${-2 * x} 0)`}"/>` +
        `<path d="M${x + (x < 0 ? -6 : 6)} ${y + 16} q-6 14 0 20 q6 -6 0 -20 z" fill="#BFE3FF" stroke="${L}" stroke-width="3"/>`;
      return s;
    }).join("");
  };

  const mouth = (ex, m) => {
    let s = `<ellipse cx="0" cy="-186" rx="16" ry="11" fill="${COLORS.nose}"/><ellipse cx="-5" cy="-190" rx="5" ry="3" fill="#FFF" opacity="0.7"/>`;
    const y = -170;
    if (m === 2 || ex === "excited") return s + `<path d="M-22 ${y} q22 34 44 0 z" fill="#B2475A" stroke="${L}" stroke-width="5" stroke-linejoin="round"/><path d="M-10 ${y + 14} q10 16 20 0 z" fill="${COLORS.tongue}"/>`;
    if (m === 1 || ex === "surprised") return s + `<ellipse cx="0" cy="${y + 8}" rx="11" ry="10" fill="#B2475A" stroke="${L}" stroke-width="4"/>`;
    if (ex === "happy") return s + `<path d="M-22 ${y} q11 12 22 0 q11 12 22 0" fill="none" stroke="${L}" stroke-width="5" stroke-linecap="round"/><path d="M-8 ${y + 6} q8 18 16 0 z" fill="${COLORS.tongue}" stroke="${L}" stroke-width="3"/>`;
    if (ex === "sad") return s + `<path d="M-16 ${y + 10} q16 -12 32 0" fill="none" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
    return s + `<path d="M-20 ${y} q10 10 20 0 q10 10 20 0" fill="none" stroke="${L}" stroke-width="5" stroke-linecap="round"/>`;
  };

  function svg(o = {}) {
    const ex = o.expression || "neutral", m = o.mouth === undefined ? null : o.mouth;
    const wag = Math.sin((o.wag || 0) * Math.PI * 2) * 22;
    const x = o.x || 0, y = o.y || 0, sc = o.scale || 1, fl = o.flip ? -1 : 1;
    let s = "";
    // 꼬리(몸 뒤, 흔들림)
    s += `<g transform="rotate(${wag} 70 -60)"><path d="M70 -60 q60 -10 70 -70 q8 -30 -14 -26 q-6 40 -60 64 z" fill="${COLORS.fur}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/></g>`;
    // 몸(앉은 복슬 몸)
    s += `<path d="M-96 0 Q-120 -40 -100 -90 Q-110 -130 -70 -140 L70 -140 Q110 -130 100 -90 Q120 -40 96 0 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="8" stroke-linejoin="round"/>`;
    s += `<path d="M-40 -60 q10 -10 20 0 M20 -70 q10 -10 20 0" fill="none" stroke="${COLORS.furShade}" stroke-width="6" stroke-linecap="round"/>`;
    // 앞발
    const pawUp = o.paw === "up" || o.paw === "wave";
    s += `<ellipse cx="-40" cy="-8" rx="28" ry="18" fill="${COLORS.fur}" stroke="${L}" stroke-width="7"/>`;
    if (!pawUp) s += `<ellipse cx="40" cy="-8" rx="28" ry="18" fill="${COLORS.fur}" stroke="${L}" stroke-width="7"/>`;
    // 목줄 + 이름표
    s += `<path d="M-74 -136 Q0 -112 74 -136 L72 -116 Q0 -92 -72 -116 Z" fill="${COLORS.collar}" stroke="${L}" stroke-width="6" stroke-linejoin="round"/>`;
    s += `<circle cx="0" cy="-96" r="14" fill="${COLORS.tag}" stroke="${L}" stroke-width="5"/>`;
    // 머리(크고 둥근 복슬 머리)
    s += `<path d="M-112 -200 Q-124 -300 -60 -320 Q0 -344 60 -320 Q124 -300 112 -200 Q108 -140 0 -134 Q-108 -140 -112 -200 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="8" stroke-linejoin="round"/>`;
    s += `<path d="M-30 -326 q10 -22 24 -6 q12 -20 26 4" fill="${COLORS.fur}" stroke="${L}" stroke-width="6" stroke-linejoin="round"/>`;
    // 축 처진 귀(끝이 연갈색)
    s += `<path d="M-96 -286 Q-150 -270 -142 -190 Q-136 -160 -110 -176 Q-96 -230 -80 -280 Z" fill="${COLORS.ear}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/>`;
    s += `<path d="M96 -286 Q150 -270 142 -190 Q136 -160 110 -176 Q96 -230 80 -280 Z" fill="${COLORS.ear}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/>`;
    // 오른쪽 눈 얼룩
    s += `<path d="M18 -246 Q46 -262 76 -244 Q86 -214 70 -190 Q40 -184 22 -200 Q12 -226 18 -246 Z" fill="${COLORS.ear}" opacity="0.75"/>`;
    // 볼
    s += `<ellipse cx="-74" cy="-178" rx="14" ry="8" fill="${COLORS.blush}" opacity="0.8"/><ellipse cx="74" cy="-178" rx="14" ry="8" fill="${COLORS.blush}" opacity="0.8"/>`;
    s += eyes(ex) + mouth(ex, m);
    if (pawUp) {   // 들어 올린 오른 앞발(머리 앞)
      const a = o.paw === "wave" ? Math.sin((o.wag || 0) * Math.PI * 4) * 14 : 0;
      s += `<g transform="rotate(${a} 96 -120)"><path d="M78 -110 Q70 -190 110 -236 Q140 -232 132 -200 Q118 -160 116 -108 Z" fill="${COLORS.fur}" stroke="${L}" stroke-width="7" stroke-linejoin="round"/>` +
        `<path d="M112 -232 l4 12 M124 -226 l-2 12" stroke="${L}" stroke-width="4" stroke-linecap="round"/></g>`;
    }
    if (ex === "sleepy") s += `<text x="96" y="-300" font-family="Pretendard" font-weight="800" font-size="40" fill="${L}">z</text>`;
    return `<g transform="translate(${x} ${y}) scale(${sc * fl} ${sc})">${s}</g>`;
  }
  const shadow = (o = {}) => `<ellipse cx="${o.x || 0}" cy="${(o.y || 0) + 4}" rx="${120 * (o.scale || 1)}" ry="${16 * (o.scale || 1)}" fill="#000" opacity="0.10"/>`;
  root.Bori = { svg, shadow, COLORS, EXPRESSIONS, HEIGHT: 330 };
})(typeof window !== "undefined" ? window : globalThis);
