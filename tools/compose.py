#!/usr/bin/env python3
"""말풍선 합성 도구 — episodes/<id>/episode.json + raw/ 컷 이미지 → out/ 게시용 4:5 JPG

사용
  python3 tools/compose.py <id>                 합성 + 발행 대장에 '검토대기'로 등록
  python3 tools/compose.py <id> --placeholder   원본 컷이 없으면 회색 자리 이미지로 대신(배치 미리보기용)
  python3 tools/compose.py <id> --no-ledger     대장은 건드리지 않고 이미지만

글자 종류(texts[].type)
  narration  위쪽 네모 칸(설명)
  speech     말풍선. "at":[cx,cy](풍선 중심)·"to":[x,y](꼬리가 가리킬 인물 머리 쪽)를 주면 그림 기준 위치,
             없으면 아래쪽에 쌓는다. 좌표는 게시용 1080×1350 기준. who 가 'AI' 면 주황 테두리
  big        가운데 큰 글자(결과 숫자 컷). "y": 0.25 처럼 세로 위치(0~1)를 줄 수 있다
"""
import argparse, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
LEDGER = ROOT / "data" / "posts.json"
W, H = 1080, 1350
M = 40                       # 바깥 여백
INK = (25, 25, 25)
PAPER = (255, 255, 255)
AI_LINE = (255, 122, 61)     # AI 비서 말풍선 테두리(포인트 주황 #FF7A3D) — 위치와 상관없이 누가 말하는지 보이게
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
    str(ROOT / "tools" / "fonts" / "font.ttf"),
]
KOREAN_INDEX = 1  # .ttc 안에서 KR 글꼴 순서(JP=0, KR=1, SC=2, TC=3, HK=4)


def font(size):
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size, index=KOREAN_INDEX if p.endswith(".ttc") else 0)
            except OSError:
                return ImageFont.truetype(p, size)
    sys.exit("한글 글꼴이 없습니다. fonts-noto-cjk 설치 또는 tools/fonts/font.ttf 추가")


def wrap(draw, text, fnt, width):
    """글자 단위로 줄바꿈(한글은 띄어쓰기 단위가 길 수 있어 글자 기준)."""
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
                continue
            if cur:
                lines.append(cur)
            cur = ""
            for ch in word:                       # 한 단어가 너무 길면 글자 단위로 자름
                if draw.textlength(cur + ch, font=fnt) <= width:
                    cur += ch
                else:
                    lines.append(cur); cur = ch
        lines.append(cur)
    return lines


def cover(im):
    """원본을 4:5 로 가운데 잘라 1080×1350 에 꽉 채움."""
    im = im.convert("RGB")
    w, h = im.size
    if w / h > W / H:
        nw = int(h * W / H); x0 = (w - nw) // 2; im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w * H / W); y0 = (h - nh) // 2; im = im.crop((0, y0, w, y0 + nh))
    return im.resize((W, H), Image.LANCZOS)


def placeholder(n, prompt):
    im = Image.new("RGB", (W, H), (214, 214, 210))
    d = ImageDraw.Draw(im)
    f = font(34)
    y = H // 3
    for ln in wrap(d, f"[{n}컷 이미지 자리]\n{prompt}", f, W - 2 * 120)[:10]:
        d.text((120, y), ln, font=f, fill=(110, 110, 105)); y += 48
    return im


def narration(d, text, top):
    f = font(40); pad = 26
    lines = wrap(d, text, f, W - 2 * M - 2 * pad)
    lh = 56
    h = pad * 2 + lh * len(lines) - 8
    d.rectangle((M, top, W - M, top + h), fill=PAPER, outline=INK, width=5)
    y = top + pad - 4
    for ln in lines:
        d.text((M + pad, y), ln, font=f, fill=INK); y += lh
    return top + h + 18


def speech(d, text, who, bottom):
    f = font(44); pad = 30
    maxw = W - 2 * M - 120
    lines = wrap(d, text, f, maxw - 2 * pad)
    lh = 62
    tw = max(d.textlength(ln, font=f) for ln in lines)
    bw = int(tw + 2 * pad); bh = pad * 2 + lh * len(lines) - 10
    right = str(who).upper() == "AI"
    x0 = W - M - bw if right else M
    y0 = bottom - bh
    # 꼬리(말풍선 위쪽, 인물 쪽을 가리킴)
    tx = x0 + bw - 90 if right else x0 + 90
    line = AI_LINE if right else INK
    lw = 7 if right else 5
    d.polygon([(tx - 26, y0 + 4), (tx + 26, y0 + 4), (tx + (34 if right else -34), y0 - 46)], fill=PAPER, outline=line)
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=42, fill=PAPER, outline=line, width=lw)
    d.line((tx - 22, y0 + 3, tx + 22, y0 + 3), fill=PAPER, width=lw + 4)    # 꼬리와 풍선 이음새 지우기
    d.line((tx - 26, y0 + 4, tx + (34 if right else -34), y0 - 46), fill=line, width=lw)
    d.line((tx + 26, y0 + 4, tx + (34 if right else -34), y0 - 46), fill=line, width=lw)
    y = y0 + pad - 6
    for ln in lines:
        d.text((x0 + pad, y), ln, font=f, fill=INK); y += lh
    return y0 - 70


def speech_at(d, text, who, at, to, min_w=0, min_h=0):
    """그림 기준 말풍선: at=[cx, cy] 풍선 중심, to=[x, y] 꼬리가 가리킬 곳(말하는 인물의 머리·입 쪽).
    좌표는 게시용 1080×1350 기준. 꼬리는 목표 쪽 변에서 나와 목표 방향으로 최대 70px 뻗는다."""
    f = font(44); pad = 30
    maxw = W - 2 * M - 120
    lines = wrap(d, text, f, maxw - 2 * pad)
    lh = 62
    tw = max(d.textlength(ln, font=f) for ln in lines)
    bw = int(tw + 2 * pad); bh = pad * 2 + lh * len(lines) - 10
    bw, bh = max(bw, min_w), max(bh, min_h)        # 원본에 생긴 빈 말풍선 등을 덮을 때 최소 크기
    x0 = int(min(max(at[0] - bw / 2, M), W - M - bw)); y0 = int(min(max(at[1] - bh / 2, M), H - M - 50 - bh))
    x1, y1 = x0 + bw, y0 + bh
    ai = str(who).upper() == "AI"
    line = AI_LINE if ai else INK
    lw = 7 if ai else 5
    tx, ty = to
    # 꼬리가 나올 변과 밑변 중심
    if ty < y0:   side, bx, by = "top", min(max(tx, x0 + 60), x1 - 60), y0
    elif ty > y1: side, bx, by = "bottom", min(max(tx, x0 + 60), x1 - 60), y1
    elif tx < x0: side, bx, by = "left", x0, min(max(ty, y0 + 45), y1 - 45)
    else:         side, bx, by = "right", x1, min(max(ty, y0 + 45), y1 - 45)
    vx, vy = tx - bx, ty - by
    n = max(1.0, (vx * vx + vy * vy) ** 0.5)
    ln_ = min(70.0, n * 0.8)
    px, py = bx + vx / n * ln_, by + vy / n * ln_
    if side in ("top", "bottom"):
        a, b = (bx - 24, by), (bx + 24, by)
    else:
        a, b = (bx, by - 22), (bx, by + 22)
    d.polygon([a, b, (px, py)], fill=PAPER, outline=line)
    d.rounded_rectangle((x0, y0, x1, y1), radius=42, fill=PAPER, outline=line, width=lw)
    d.line((a[0], a[1], b[0], b[1]), fill=PAPER, width=lw + 4)     # 이음새 지우기
    d.line((a[0], a[1], px, py), fill=line, width=lw)
    d.line((b[0], b[1], px, py), fill=line, width=lw)
    y = y0 + (bh - (lh * len(lines) - 10)) / 2 - 6
    for ln in lines:
        d.text((x0 + (bw - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=INK); y += lh


def big(d, text, yc=0.5):
    """yc: 글자 묶음의 세로 중심(0=맨 위, 1=맨 아래). 인물이 가운데 있으면 0.25 처럼 올린다."""
    f = font(96)
    lines = wrap(d, text, f, W - 2 * M - 40)
    lh = 120
    y = int(H * yc) - lh * len(lines) // 2
    for ln in lines:
        x = (W - d.textlength(ln, font=f)) / 2
        d.text((x, y), ln, font=f, fill=PAPER, stroke_width=10, stroke_fill=INK); y += lh


def page_no(d, i, n):
    f = font(28); s = f"{i}/{n}"
    d.text((W - M - d.textlength(s, font=f), H - M - 30), s, font=f, fill=PAPER, stroke_width=4, stroke_fill=INK)


def find_raw(ep_dir, i):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = ep_dir / "raw" / f"{i:02d}{ext}"
        if p.exists():
            return p
    return None


def compose(eid, use_placeholder):
    ep_dir = ROOT / "episodes" / eid
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    panels = ep["panels"]
    out = ep_dir / "out"; out.mkdir(exist_ok=True)
    for old in out.glob("*.jpg"):
        old.unlink()
    files = []
    for i, pn in enumerate(panels, 1):
        src = find_raw(ep_dir, i)
        if src:
            im = Image.open(src)
            if ep.get("toon"):                 # 만화풍 그림체(무료, 코드)
                import numpy as np, cv2
                from toonify import toon
                im = Image.fromarray(cv2.cvtColor(toon(cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)), cv2.COLOR_BGR2RGB))
            im = cover(im)
        elif use_placeholder:
            im = placeholder(i, pn.get("prompt", ""))
        else:
            sys.exit(f"원본 컷 없음: episodes/{eid}/raw/{i:02d}.png (미리보기는 --placeholder)")
        if ep.get("style") == "v2":             # 만화 틀 v2(tools/comic_v2.py)
            import comic_v2
            im = comic_v2.draw_panel(im, pn, ep, i, len(panels))
            dst = out / f"{i:02d}.jpg"; im.save(dst, "JPEG", quality=92)
            files.append(str(dst.relative_to(ROOT))); print(f"  {dst.relative_to(ROOT)}")
            continue
        d = ImageDraw.Draw(im)
        top, bottom = M, H - M - 50
        for t in pn.get("texts", []):
            if t["type"] == "narration":
                top = narration(d, t["text"], top)
        for t in pn.get("texts", []):          # 위치를 준 말풍선은 그림 기준으로
            if t["type"] == "speech" and "at" in t:
                speech_at(d, t["text"], t.get("who", ""), t["at"], t.get("to", t["at"]), t.get("min_w", 0), t.get("min_h", 0))
        for t in reversed([t for t in pn.get("texts", []) if t["type"] == "speech" and "at" not in t]):
            bottom = speech(d, t["text"], t.get("who", ""), bottom)
        for t in pn.get("texts", []):
            if t["type"] == "big":
                big(d, t["text"], t.get("y", 0.5))
        page_no(d, i, len(panels))
        dst = out / f"{i:02d}.jpg"
        im.save(dst, "JPEG", quality=92)
        files.append(str(dst.relative_to(ROOT)))
        print(f"  {dst.relative_to(ROOT)}")
    return ep, files


def register(ep, files):
    xs = json.loads(LEDGER.read_text(encoding="utf-8"))
    it = next((x for x in xs if x.get("id") == ep["id"]), None)
    if it and it.get("status") in ("승인", "게시완료"):
        sys.exit(f"대장의 {ep['id']} 가 이미 '{it['status']}' 상태라 덮어쓰지 않습니다.")
    if not it:
        it = {"id": ep["id"]}; xs.append(it)
    it.update({"title": ep.get("title", ""), "caption": ep.get("caption", ""), "hashtags": ep.get("hashtags", ""),
               "files": files, "kind": "carousel", "status": "검토대기", "url": ""})
    LEDGER.write_text(json.dumps(xs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"대장 등록: {ep['id']} → 검토대기")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--placeholder", action="store_true")
    ap.add_argument("--no-ledger", action="store_true")
    a = ap.parse_args()
    ep, files = compose(a.id, a.placeholder)
    if not a.no_ledger:
        register(ep, files)
