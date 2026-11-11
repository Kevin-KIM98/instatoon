"""만화 틀 v2 — episode.json 에 "style": "v2" 가 있으면 compose.py 가 이 모듈로 글자·틀을 그린다.

- 그림체: "toon": true 면 사진을 만화풍으로(tools/toonify.py)
- 글꼴: 둥근 고딕(tools/fonts/round.ttf, 나눔스퀘어라운드 Bold, OFL)
- 말풍선: 그림자 + 캐릭터 색 테두리 + 이름표(보리·버터·집사)
- 설명 칸: 둥근 크림색 칸 + 왼쪽 주황 띠
- 첫 장: 회차 배지 + 제목 띠 / 모든 장: 둥근 흰 테두리, 아래 브랜드·쪽 점
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
W, H, M = 1080, 1350, 40
INK = (48, 44, 52)
CREAM = (255, 250, 240)
ORANGE = (255, 122, 61)
WHO = {"보리": (242, 166, 90), "버터": (196, 140, 80), "집사": (140, 150, 165)}
BRAND = "작은 이웃들"


def F(size):
    return ImageFont.truetype(str(ROOT / "tools" / "fonts" / "round.ttf"), size)


def wrap(d, text, f, width):
    out = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            t = (cur + " " + word).strip()
            if d.textlength(t, font=f) <= width:
                cur = t
            else:
                if cur:
                    out.append(cur)
                cur = word
        out.append(cur)
    return out


def shadow(im, box, radius, off=8, blur=10, alpha=70):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([box[0] + off // 2, box[1] + off, box[2] + off // 2, box[3] + off], radius, fill=(0, 0, 0, alpha))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))


def narration(im, text, top):
    d = ImageDraw.Draw(im); f = F(40); pad = 28
    lines = wrap(d, text, f, W - 2 * M - 2 * pad - 14)
    h = pad * 2 + 54 * len(lines) - 6
    box = [M, top, W - M, top + h]
    shadow(im, box, 26, 6, 8, 50)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 26, fill=CREAM + (245,), outline=INK, width=4)
    d.rounded_rectangle([M + 14, top + 16, M + 24, top + h - 16], 5, fill=ORANGE)
    y = top + pad - 4
    for ln in lines:
        d.text((M + pad + 18, y), ln, font=f, fill=INK); y += 54
    return top + h + 18


def speech(im, text, who, at, to, min_w=0, min_h=0):
    d = ImageDraw.Draw(im); f = F(44); pad = 30; lh = 60
    lines = wrap(d, text, f, W - 2 * M - 160)
    tw = max(d.textlength(l, font=f) for l in lines)
    bw = max(int(tw + 2 * pad), min_w); bh = max(pad * 2 + lh * len(lines) - 8, min_h)
    x0 = int(min(max(at[0] - bw / 2, M), W - M - bw)); y0 = int(min(max(at[1] - bh / 2, M + 30), H - M - 70 - bh))
    x1, y1 = x0 + bw, y0 + bh
    col = WHO.get(who, INK)
    tx, ty = to
    bx = min(max(tx, x0 + 60), x1 - 60)
    down = ty > y1
    by = y1 if down else y0
    tip = (bx + (tx - bx) * 0.25, by + (34 if down else -34) + (min(36, max(0, ty - y1)) if down else -min(36, max(0, y0 - ty))))
    shadow(im, [x0, y0, x1, y1], 40)
    d = ImageDraw.Draw(im)
    tail = [(bx - 22, by), (bx + 22, by), tip]
    d.polygon(tail, fill=(255, 255, 255, 255))
    d.line([tail[0], tip, tail[1]], fill=col, width=6, joint="curve")
    d.rounded_rectangle([x0, y0, x1, y1], 40, fill=(255, 255, 255, 255), outline=col, width=6)
    d.line([(bx - 19, by), (bx + 19, by)], fill=(255, 255, 255, 255), width=8)
    y = y0 + (bh - (lh * len(lines) - 8)) / 2 - 4
    for l in lines:
        d.text((x0 + (bw - d.textlength(l, font=f)) / 2, y), l, font=f, fill=INK); y += lh
    if who in WHO:                       # 이름표
        nf = F(26); nw = d.textlength(who, font=nf) + 28
        d.rounded_rectangle([x0 + 22, y0 - 20, x0 + 22 + nw, y0 + 18], 19, fill=col)
        d.text((x0 + 36, y0 - 16), who, font=nf, fill=(255, 255, 255))


YELLOW = (255, 210, 63)


def hook_block(im, ep, top=M + 26, width=W):
    """첫 장 훅: 노란 배지 + 큰 두 줄 제목(첫 줄 노랑, 둘째 줄 흰색) + 영어 한 줄. 위쪽 어두운 그라데이션 위에 그린다.
    ep: number, title, hook(["첫 줄", "둘째 줄"], 없으면 title), hook_en(선택). 그린 뒤 아래쪽 y 를 돌려준다."""
    lines = ep.get("hook") or [ep.get("title", "")]
    en = ep.get("hook_en", "")
    hh = 150 + 86 * len(lines) + (50 if en else 0)
    grad = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
    for y in range(top - 60, top + hh + 60):
        k = 1 - max(0, (y - (top + hh - 40))) / 100
        gd.line([(0, y), (width, y)], fill=(20, 16, 24, int(175 * max(0, min(1, k)))))
    im.alpha_composite(grad)
    d = ImageDraw.Draw(im)
    bf = F(34); badge = f"{BRAND} · EP.{ep['number']}" if ep.get("number") else BRAND
    bw = d.textlength(badge, font=bf) + 48
    y = top + 14
    d.rounded_rectangle([(width - bw) / 2, y, (width + bw) / 2, y + 56], 28, fill=YELLOW)
    d.text(((width - bw) / 2 + 24, y + 9), badge, font=bf, fill=(40, 30, 20))
    y += 78
    for i, ln in enumerate(lines):
        size = 76
        f = F(size)
        while d.textlength(ln, font=f) > width - 2 * M - 40 and size > 44:
            size -= 4; f = F(size)
        d.text(((width - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=YELLOW if i == 0 and len(lines) > 1 else (255, 255, 255),
               stroke_width=8, stroke_fill=(30, 26, 34))
        y += 86
    if en:
        ef = F(32)
        d.text(((width - d.textlength(en, font=ef)) / 2, y + 2), en, font=ef, fill=(255, 255, 255), stroke_width=5, stroke_fill=(30, 26, 34))
        y += 50
    return y + 16


def frame(im, i, n):
    d = ImageDraw.Draw(im)
    # 둥근 흰 테두리(바깥 모서리는 크림색)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([14, 14, W - 15, H - 15], 46, fill=255)
    bg = Image.new("RGBA", im.size, CREAM + (255,))
    bg.paste(im, (0, 0), mask)
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([14, 14, W - 15, H - 15], 46, outline=(255, 255, 255), width=10)
    # 아래: 브랜드 + 쪽 점
    f = F(26)
    bw = d.textlength(BRAND, font=f) + 30
    d.rounded_rectangle([M, H - M - 46, M + bw, H - M - 6], 20, fill=(255, 255, 255, 230))
    d.text((M + 15, H - M - 42), BRAND, font=f, fill=INK)
    cx = W - M - 22 * n
    for k in range(n):
        r = 8 if k + 1 == i else 6
        x = cx + k * 22
        d.ellipse([x - r, H - M - 26 - r, x + r, H - M - 26 + r], fill=ORANGE if k + 1 == i else (255, 255, 255), outline=INK, width=2)
    return bg


def draw_panel(im, pn, ep, i, n):
    im = im.convert("RGBA")
    top = M + 20
    first = i == 1 and ep.get("number") and not ep.get("no_title")
    nar = [t for t in pn.get("texts", []) if t["type"] == "narration"]
    if first:                              # 첫 장: 위에 훅 제목, 설명 칸은 아래로
        hook_block(im, ep)
        d = ImageDraw.Draw(im)
        y = H - M - 70
        for t in reversed(nar):
            f = F(40); lines = wrap(d, t["text"], f, W - 2 * M - 2 * 28 - 14)
            h = 56 + 54 * len(lines) - 6
            narration(im, t["text"], y - h); y -= h + 18
    else:
        for t in nar:
            top = narration(im, t["text"], top)
    for t in pn.get("texts", []):
        if t["type"] == "speech":
            at = list(t.get("at", [W // 2, H - 300]))
            if first:
                at[1] = max(at[1], 520)       # 첫 장 말풍선은 훅 제목 아래로
            speech(im, t["text"], t.get("who", ""), at, t.get("to", [W // 2, H]), t.get("min_w", 0), t.get("min_h", 0))
    return frame(im, i, n).convert("RGB")
