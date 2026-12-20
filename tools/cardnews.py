#!/usr/bin/env python3
"""생활 꿀팁·상식 퀴즈 카드뉴스(사진 없이 코드로 디자인) — episode.json 의 "series": "quiz"

사용
  python3 tools/cardnews.py <id>              episodes/<id>/out/01.jpg … (1080×1350) + 대장에 '검토대기' 등록
  python3 tools/cardnews.py <id> --no-ledger  이미지만 다시 만들기

- 장 종류(type): cover · choices · answer · explain · tips · cta  (형식은 episodes/q001/episode.json)
- HTML(글꼴 tools/fonts) → Playwright(tools/shot.js) 캡처. 그림 생성 모델을 쓰지 않는다.
- 릴스 프레임(1080×1920)은 tools/quiz_reel.py 가 frames() 로 같은 디자인을 다시 쓴다.
"""
import argparse, html, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools" / "fonts"
BRAND = "작은 이웃들"

CSS = """
@font-face{font-family:Head;src:url('%(f)s/square_b.ttf')}
@font-face{font-family:Round;src:url('%(f)s/round.ttf');font-weight:700}
@font-face{font-family:Round;src:url('%(f)s/round_r.ttf');font-weight:400}
:root{--bg:#FFF6E5;--ink:#1F2A44;--yel:#FFD43B;--o:#2F80ED;--x:#FF5A4E;--mute:#8C8A84;--card:#FFFFFF;--line:#F0E3C8}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%(w)dpx;height:%(h)dpx;overflow:hidden;background:var(--bg)}
body{font-family:Round,'NanumSquareRound',sans-serif;color:var(--ink);position:relative;word-break:keep-all}
.emo{font-family:'Noto Color Emoji'}
.slide{position:absolute;left:0;top:%(top)dpx;width:1080px;height:1350px;padding:64px 72px;display:flex;flex-direction:column;
  background:radial-gradient(circle at 88%% 8%%,#FFE9A8 0,rgba(255,233,168,0) 340px),var(--bg)}
.top{display:flex;justify-content:space-between;align-items:center}
.badge{background:var(--yel);border-radius:999px;padding:14px 28px;font:700 34px Round;letter-spacing:-.5px}
.qn{font:400 40px Head;color:var(--ink);opacity:.35}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:center;font:700 32px Round;color:var(--mute)}
.dots{display:flex;gap:12px}.dots i{width:14px;height:14px;border-radius:50%%;background:#E4D6B8}.dots i.on{width:40px;border-radius:8px;background:var(--ink)}
.body{flex:1;display:flex;flex-direction:column;justify-content:center}
h1{font:400 92px/1.22 Head;letter-spacing:-2px}
h2{font:400 78px/1.2 Head;letter-spacing:-2px;margin-bottom:48px}
mark{background:linear-gradient(transparent 58%%,var(--yel) 58%%,var(--yel) 92%%,transparent 92%%);color:inherit;padding:0 4px}
.kicker{align-self:flex-start;border:4px solid var(--ink);border-radius:999px;padding:10px 26px;font:700 34px Round;margin-bottom:36px}
.ox{display:flex;gap:40px;justify-content:center;margin-top:56px}
.c{width:190px;height:190px;border-radius:50%%;display:flex;align-items:center;justify-content:center;color:#fff;font:400 120px Head;box-shadow:0 14px 0 rgba(31,42,68,.12)}
.c.o{background:var(--o)}.c.x{background:var(--x)}
.cover{align-items:center;text-align:center}.cover .kicker{align-self:center}
.hero{width:300px;height:300px;border-radius:50%%;background:#FFE8A3;display:flex;align-items:center;justify-content:center;font-size:190px;margin-bottom:44px}.hero span{transform:rotate(-12deg)}
.choice{display:flex;align-items:center;gap:40px;background:var(--card);border-radius:44px;padding:44px 48px;margin-bottom:36px;box-shadow:0 10px 0 var(--line)}
.choice .c{width:150px;height:150px;font-size:96px;flex:none}
.choice p{font:700 54px/1.35 Round;white-space:pre-line;letter-spacing:-1px}
.ans{align-items:center;text-align:center}
.ans .lab{font:400 64px Head;margin-bottom:36px}
.ans .big{width:520px;height:520px;border-radius:50%%;display:flex;align-items:center;justify-content:center;color:#fff;font:400 400px/1 Head;box-shadow:0 22px 0 rgba(31,42,68,.12)}
.ans .line{font:400 70px/1.3 Head;margin-top:60px;white-space:pre-line;letter-spacing:-1.5px}
.pt{display:flex;gap:30px;align-items:flex-start;margin-bottom:40px}
.num{flex:none;width:76px;height:76px;border-radius:50%%;background:var(--yel);display:flex;align-items:center;justify-content:center;font:400 44px Head}
.pt p{font:700 46px/1.42 Round;white-space:pre-line;letter-spacing:-1px;padding-top:6px}
.src{font:400 27px/1.4 Round;color:var(--mute);margin-top:12px}
.tip{display:flex;align-items:center;background:var(--card);border-radius:36px;padding:36px 44px;margin-bottom:30px;box-shadow:0 10px 0 var(--line)}
.tip .k{flex:none;width:330px;font:700 40px/1.3 Round;color:var(--o)}
.tip .v{font:400 52px/1.3 Head;letter-spacing:-1px}
.cta{text-align:center;align-items:center}
.cta h1{font-size:104px;margin-bottom:56px}
.btns{display:flex;gap:36px}
.btn{width:400px;border-radius:44px;padding:40px 0;color:#fff;display:flex;flex-direction:column;align-items:center;gap:14px;box-shadow:0 14px 0 rgba(31,42,68,.14)}
.btn b{font:400 120px/1 Head}.btn span{font:700 44px Round}
.btn.o{background:var(--o)}.btn.x{background:var(--x)}
.cta .line{font:400 60px Head;margin-top:64px;letter-spacing:-1px}
.cta .sub{font:700 40px Round;color:var(--mute);margin-top:22px}
.cta .next{margin-top:56px;background:var(--ink);color:#fff;border-radius:999px;padding:18px 40px;font:700 38px Round}
/* 릴스 띠 */
.band{position:absolute;left:0;top:0;width:1080px;height:%(top)dpx;background:var(--ink);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;text-align:center}
.band .badge{font-size:32px;padding:10px 26px;margin-bottom:8px}
.band .h{font:400 66px/1.18 Head;color:#fff;letter-spacing:-1.5px}.band .h.y{color:var(--yel)}
.band .en{font:700 30px Round;color:#C9CED8}
.bottom{position:absolute;left:0;top:%(btm)dpx;width:1080px;height:%(bh)dpx;background:var(--ink);display:flex;align-items:center;justify-content:center;font:700 38px Round;color:#fff}
.cd{position:absolute;left:0;top:%(top)dpx;width:1080px;height:1350px;background:rgba(31,42,68,.55);display:flex;align-items:center;justify-content:center}
.cd div{width:420px;height:420px;border-radius:50%%;background:var(--yel);display:flex;align-items:center;justify-content:center;font:400 300px/1 Head;color:var(--ink)}
/* 릴스 B안 첫 화면(전체 화면 질문) */
.op{position:absolute;inset:0;background:var(--ink);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 60px}
.op .badge{font-size:40px;padding:14px 34px;margin-bottom:56px}
.op .hero{width:330px;height:330px;font-size:210px;margin-bottom:56px}
.op h1{font:400 92px/1.24 Head;color:#fff;letter-spacing:-3px;white-space:nowrap}
.op h1 mark{background:none;color:var(--yel);padding:0}
.op .ox{margin-top:80px;gap:56px}.op .c{width:250px;height:250px;font-size:160px;box-shadow:none}
.op .tm{margin-top:80px;font:700 52px Round;color:var(--yel)}
.op .cdn{position:absolute;inset:0;background:rgba(31,42,68,.6);display:flex;align-items:center;justify-content:center}
.op .cdn div{width:460px;height:460px;border-radius:50%%;background:var(--yel);display:flex;align-items:center;justify-content:center;font:400 330px/1 Head;color:var(--ink)}
"""


def esc(s):
    return html.escape(s)


def br(s):
    return esc(s).replace("\n", "<br>")


def slide_html(ep, s, i, n):
    t = s["type"]
    top = f'<div class="top"><div class="badge">{BRAND} · 생활 퀴즈</div><div class="qn">Q.{ep["number"]}</div></div>'
    dots = "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(1, n + 1))
    hint = "넘겨서 확인 →" if i < n else "저장 · 공유"
    foot = f'<div class="foot"><div class="dots">{dots}</div><div>{hint}</div></div>'
    if t == "cover":
        q = [esc(x) for x in s["q"]]
        if s.get("mark"):
            m = esc(s["mark"]); q = [x.replace(m, f"<mark>{m}</mark>") for x in q]
        body = (f'<div class="body cover"><div class="hero"><span class="emo">{ep.get("emoji", "")}</span></div><div class="kicker">{esc(s["kicker"])}</div>'
                f'<h1>{"<br>".join(q)}</h1><div class="ox"><div class="c o">O</div><div class="c x">X</div></div></div>')
    elif t == "choices":
        body = (f'<div class="body"><h2>{esc(s["title"])}</h2>'
                f'<div class="choice"><div class="c o">O</div><p>{esc(s["o"])}</p></div>'
                f'<div class="choice"><div class="c x">X</div><p>{esc(s["x"])}</p></div></div>')
    elif t == "answer":
        a = s["ans"]
        body = (f'<div class="body ans"><div class="lab">정답은</div>'
                f'<div class="big" style="background:var(--{"o" if a == "O" else "x"})">{a}</div><div class="line">{esc(s["line"])}</div></div>')
    elif t == "explain":
        pts = "".join(f'<div class="pt"><div class="num">{k}</div><p>{esc(p)}</p></div>' for k, p in enumerate(s["points"], 1))
        body = f'<div class="body"><h2>{esc(s["title"])}</h2>{pts}<div class="src">{esc(s.get("source", ""))}</div></div>'
    elif t == "tips":
        its = "".join(f'<div class="tip"><div class="k">{esc(k)}</div><div class="v">{esc(v)}</div></div>' for k, v in s["items"])
        body = f'<div class="body"><h2>{esc(s["title"])}</h2>{its}</div>'
    elif t == "cta":
        body = (f'<div class="body cta"><h1>{esc(s["title"])}</h1><div class="btns">'
                f'<div class="btn o"><b>O</b><span>{esc(s["o"])}</span></div><div class="btn x"><b>X</b><span>{esc(s["x"])}</span></div></div>'
                f'<div class="line">{esc(s["line"])}</div><div class="sub">{esc(s.get("sub", ""))}</div>'
                + (f'<div class="next">{esc(s["next"])}</div>' if s.get("next") else "") + '</div>')
    else:
        sys.exit(f"모르는 장 종류: {t}")
    return f'<div class="slide">{top}{body}{foot}</div>'


def page(inner, w, h, top=0):
    css = CSS % {"f": FONTS.as_posix(), "w": w, "h": h, "top": top, "btm": top + 1350, "bh": max(h - top - 1350, 0)}
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{inner}</body></html>'


def shoot(jobs):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(jobs, f)
    r = subprocess.run(["node", str(ROOT / "tools" / "shot.js"), f.name], capture_output=True, text=True)
    if r.returncode:
        sys.exit("캡처 실패:\n" + r.stderr[-1500:])


def render(eid):
    from PIL import Image
    ed = ROOT / "episodes" / eid
    ep = json.loads((ed / "episode.json").read_text())
    out = ed / "out"; out.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp()); jobs = []
    n = len(ep["slides"])
    for i, s in enumerate(ep["slides"], 1):
        h = tmp / f"{i:02d}.html"; h.write_text(page(slide_html(ep, s, i, n), 1080, 1350))
        jobs.append({"html": str(h), "out": str(tmp / f"{i:02d}.png"), "w": 1080, "h": 1350})
    shoot(jobs)
    files = []
    for i in range(1, n + 1):
        dst = out / f"{i:02d}.jpg"
        Image.open(tmp / f"{i:02d}.png").convert("RGB").save(dst, "JPEG", quality=93)
        files.append(dst.relative_to(ROOT).as_posix())
    print("\n".join(files))
    return ep, files


def frames(ep, tmpdir, countdown_slide=None, countdown=3):
    """릴스용 1080×1920 프레임: 위 훅 띠 + 카드 + 아래 띠. 카운트다운 프레임도 만든다. 반환 {이름: png 경로}."""
    TOP, H = 370, 1920
    h1, h2 = ep["hook"]
    band = (f'<div class="band"><div class="badge">{BRAND} · 생활 퀴즈 Q.{ep["number"]}</div>'
            f'<div class="h y">{esc(h1)}</div><div class="h">{esc(h2)}</div><div class="en">{esc(ep.get("hook_en", ""))}</div></div>')
    bottom = '<div class="bottom">끝까지 보고 댓글로 O / X !</div><style>.slide .foot{visibility:hidden}</style>'
    n = len(ep["slides"]); jobs = []; res = {}

    def add(name, inner):
        hp = Path(tmpdir) / f"{name}.html"; hp.write_text(page(band + inner + bottom, 1080, H, TOP))
        res[name] = str(Path(tmpdir) / f"{name}.png")
        jobs.append({"html": str(hp), "out": res[name], "w": 1080, "h": H})

    for i, s in enumerate(ep["slides"], 1):
        add(f"s{i:02d}", slide_html(ep, s, i, n))
        if i == countdown_slide:
            for k in range(countdown, 0, -1):
                add(f"s{i:02d}_cd{k}", slide_html(ep, s, i, n) + f'<div class="cd"><div>{k}</div></div>')
    shoot(jobs)
    return res


def opening_frames(ep, tmpdir, countdown=3):
    """릴스 B안 첫 화면(1080×1920 전체 화면 질문 + 카운트다운). 반환 {이름: png 경로}. 시험용."""
    s = next(x for x in ep["slides"] if x["type"] == "cover")
    q = [esc(x) for x in s["q"]]
    if s.get("mark"):
        m = esc(s["mark"]); q = [x.replace(m, f"<mark>{m}</mark>") for x in q]
    base = (f'<div class="op"><div class="badge">{BRAND} · 3초 퀴즈</div>'
            f'<div class="hero"><span class="emo">{ep.get("emoji", "")}</span></div><h1>{"<br>".join(q)}</h1>'
            f'<div class="ox"><div class="c o">O</div><div class="c x">X</div></div><div class="tm">3초 안에 맞혀 보세요!</div>')
    jobs = []; res = {}
    for name, extra in [("open", "")] + [(f"open_cd{k}", f'<div class="cdn"><div>{k}</div></div>') for k in range(countdown, 0, -1)]:
        hp = Path(tmpdir) / f"{name}.html"; hp.write_text(page(base + extra + "</div>", 1080, 1920))
        res[name] = str(Path(tmpdir) / f"{name}.png"); jobs.append({"html": str(hp), "out": res[name], "w": 1080, "h": 1920})
    shoot(jobs)
    return res


def register(ep, eid, files):
    led = ROOT / "data" / "posts.json"
    xs = json.loads(led.read_text())
    it = next((x for x in xs if x["id"] == eid), None)
    if it and it.get("status") in ("승인", "게시완료"):
        print(f"대장: {eid} 는 이미 {it['status']} — 건드리지 않음"); return
    new = {"id": eid, "title": ep["title"], "caption": ep["caption"], "hashtags": ep["hashtags"], "files": files,
           "kind": "carousel", "no_fixed_tags": True, "status": "검토대기", "url": ""}
    if it:
        it.update(new)
    else:
        xs.append(new)
    led.write_text(json.dumps(xs, ensure_ascii=False, indent=1) + "\n")
    print(f"대장: {eid} → 검토대기")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("id"); ap.add_argument("--no-ledger", action="store_true")
    a = ap.parse_args()
    ep, files = render(a.id)
    if not a.no_ledger:
        register(ep, a.id, files)
