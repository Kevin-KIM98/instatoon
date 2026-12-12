#!/usr/bin/env python3
"""Instagram Graph API 게시 도구 — 발행 대장(ledger) 항목 → 공개 URL → 컨테이너 → 게시

명령
  check                         토큰·계정·24시간 게시 쿼터 확인
  approve <id> --note "..."     영주가 승인한 편을 '승인'으로 표시(사람 승인 뒤에만)
  next                          '승인' 상태 중 가장 먼저 승인된 편 id 출력(없으면 빈 줄)
  stage <id> [--ratio 4:5]      파일을 공개 폴더(stage_dir/<id>/)에 JPG·MP4로 준비 → 커밋·푸시하면 공개 URL
  wait <id>                     공개 URL 이 열릴 때까지 대기(최대 20분)
  post <id> [--kind auto] [--yes]   게시 → 대장에 done_status + 링크 기록
  unstage <id> [--yes]          게시 끝난 공개 파일 삭제

설정: tools/ig_config.json  /  비밀: 환경변수 IG_ACCESS_TOKEN·IG_USER_ID 또는 tools/.ig_env(.gitignore)
"""
import argparse, json, os, shutil, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CFG = json.loads((HERE / "ig_config.json").read_text(encoding="utf-8"))
LEDGER = ROOT / CFG["ledger"]
STAGE = ROOT / CFG.get("stage_dir", "site/ig")
BASE = CFG["public_base"].rstrip("/")
API = "https://graph.facebook.com/" + CFG.get("api_version", "v26.0")
DONE = CFG.get("done_status", "게시완료")
APPROVED = CFG.get("approved_status", "승인")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"


def env():
    e = {}
    f = HERE / ".ig_env"
    if f.exists():
        for ln in f.read_text(encoding="utf-8").splitlines():
            if "=" in ln and not ln.strip().startswith("#"):
                k, v = ln.split("=", 1); e[k.strip()] = v.strip()
    tok = os.environ.get("IG_ACCESS_TOKEN") or e.get("IG_ACCESS_TOKEN")
    uid = os.environ.get("IG_USER_ID") or e.get("IG_USER_ID")
    if not tok or not uid:
        sys.exit("IG_ACCESS_TOKEN / IG_USER_ID 가 없습니다(환경변수 또는 tools/.ig_env).")
    return tok, uid


class ApiError(Exception):
    pass


def api(method, path, tok, _raise=False, **p):
    p["access_token"] = tok
    q = urllib.parse.urlencode(p)
    url = f"{API}/{path}" + (f"?{q}" if method == "GET" else "")
    req = urllib.request.Request(url, data=None if method == "GET" else q.encode(), method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as ex:
        msg = f"API 오류 {ex.code} {path}: {ex.read().decode(errors='replace')}"
        if _raise:
            raise ApiError(msg)
        sys.exit(msg)


def items():
    return json.loads(LEDGER.read_text(encoding="utf-8"))


def save(xs):
    LEDGER.write_text(json.dumps(xs, ensure_ascii=False, indent=CFG.get("ledger_indent", 1)) + "\n", encoding="utf-8")


def find(xs, pid):
    for x in xs:
        if x.get("id") == pid:
            return x
    sys.exit(f"대장에 id '{pid}' 가 없습니다: {LEDGER}")


def caption(it):
    cap = (it.get("caption") or "").strip()
    tags, seen = [], set()
    fixed = [] if it.get("no_fixed_tags") else CFG.get("fixed_tags", [])   # 생활 퀴즈 등 만화가 아닌 편은 #인스타툰 을 붙이지 않는다
    for t in fixed + (it.get("hashtags") or "").split():
        if t.startswith("#") and t.lower() not in seen:
            seen.add(t.lower()); tags.append(t)
    mx = CFG.get("max_tags", 5)
    if len(tags) > mx:
        print(f"  ! 해시태그 {len(tags)}개 → {mx}개로 자름: {' '.join(tags[mx:])} 제외"); tags = tags[:mx]
    suf = CFG.get("caption_suffix", "")
    if suf and suf not in cap:
        cap += "\n\n" + suf
    return (cap + ("\n\n" + " ".join(tags) if tags else "")).strip()


def approve(pid, note):
    if not note:
        sys.exit("--note 에 승인 근거(예: '2026-11-03 21:10 채팅 승인')를 적어야 합니다.")
    xs = items(); it = find(xs, pid)
    if it.get("status") == DONE:
        sys.exit(f"이미 게시됨: {it.get('url')}")
    it["status"] = APPROVED
    it["approved_at"] = time.strftime("%Y-%m-%d %H:%M")
    it["approved_note"] = note
    save(xs)
    print(f"{pid} → {APPROVED}")


def _posted_ts(x):
    """게시 시각(초). posted_at 이 없으면 memo 의 'API 게시 YYYY-MM-DD HH:MM' 에서 읽는다."""
    import re
    v = x.get("posted_at") or ""
    m = re.findall(r"API 게시 (\d{4}-\d{2}-\d{2} \d{2}:\d{2})", x.get("memo", ""))
    v = v or (m[-1] if m else "")
    try:
        return time.mktime(time.strptime(v, "%Y-%m-%d %H:%M"))
    except ValueError:
        return 0


def next_id(kind=None, min_gap_hours=0):
    """다음에 올릴 '승인' 편 id(가장 먼저 승인된 것). kind 로 종류를 좁힌다.
    min_gap_hours: 같은 종류가 그 시간 안에 이미 게시됐으면 빈 값(예약 보조 실행이 하루 두 번 올리지 않게)."""
    if kind == "carousel" and (HERE / "ig_queue" / "CAROUSEL_PAUSED").exists():
        print(""); return      # 캐러셀 게시 일시 중지(파일을 지우면 다시 올린다)
    allx = [x for x in items() if not kind or x.get("kind") == kind]
    if min_gap_hours:
        last = max([_posted_ts(x) for x in allx if x.get("status") == DONE] or [0])
        if time.time() - last < min_gap_hours * 3600:
            print(""); return
    xs = [x for x in allx if x.get("status") == APPROVED]
    xs.sort(key=lambda x: x.get("approved_at", ""))
    print(xs[0]["id"] if xs else "")


def stage(pid, ratio):
    it = find(items(), pid)
    d = STAGE / pid
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    for i, rel in enumerate(it.get("files") or [], 1):
        src = ROOT / rel
        if not src.exists(): sys.exit(f"파일 없음: {rel}")
        ext = src.suffix.lower()
        if ext in (".png", ".jpg", ".jpeg", ".webp"):
            from PIL import Image
            im = Image.open(src).convert("RGB")       # Instagram 은 JPEG 만 받는다
            if ratio:
                rw, rh = map(int, ratio.split(":")); w, h = im.size
                if w / h > rw / rh:
                    nw = int(h * rw / rh); x0 = (w - nw) // 2; im = im.crop((x0, 0, x0 + nw, h))
                else:
                    nh = int(w * rh / rw); y0 = (h - nh) // 2; im = im.crop((0, y0, w, y0 + nh))
            if im.width > 1440: im = im.resize((1440, int(im.height * 1440 / im.width)))
            dst = d / f"{i:02d}.jpg"; im.save(dst, "JPEG", quality=92)
        elif ext in (".mp4", ".mov"):
            dst = d / f"{i:02d}.mp4"
            if shutil.which("ffmpeg"):   # H.264 + AAC + faststart (오디오 트랙 유지)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                                "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", str(dst)], check=True)
            else:
                shutil.copy(src, dst)
        else:
            sys.exit(f"지원하지 않는 형식: {rel}")
        print(f"  {rel} → {BASE}/{pid}/{dst.name}")
    print("다음: 커밋·푸시 → wait → post")


def urls(pid):
    d = STAGE / pid
    fs = sorted(p.name for p in d.glob("*") if p.suffix in (".jpg", ".mp4")) if d.exists() else []
    if not fs: sys.exit("stage 된 파일이 없습니다. stage → 커밋·푸시 먼저.")
    return [f"{BASE}/{pid}/{n}" for n in fs]


def public_ok(u):
    try:   # 기본 UA(Python-urllib)는 Cloudflare 등이 봇으로 막는다 → 브라우저 UA
        with urllib.request.urlopen(urllib.request.Request(u, method="HEAD", headers={"User-Agent": UA}), timeout=30) as r:
            ct = r.headers.get("content-type", "")
            return r.status == 200 and (ct.startswith("image/") or ct.startswith("video/"))
    except Exception:
        return False


def wait(pid, limit=1200):
    us, t0 = urls(pid), time.time()
    while time.time() - t0 < limit:
        if all(public_ok(u) for u in us):
            print(f"공개 확인 {int(time.time() - t0)}초"); return
        time.sleep(30)
    sys.exit("배포 대기 시간 초과(20분)")


def ready(cid, tok):
    for _ in range(60):
        r = api("GET", cid, tok, fields="status_code,status")
        if r.get("status_code") == "FINISHED": return
        if r.get("status_code") in ("ERROR", "EXPIRED"): sys.exit(f"컨테이너 처리 실패: {r}")
        time.sleep(5)
    sys.exit("컨테이너 처리 시간 초과(5분)")


def post(pid, kind, yes):
    tok, uid = env()
    xs = items(); it = find(xs, pid)
    if it.get("status") == DONE: sys.exit(f"이미 게시됨: {it.get('url')}")
    if it.get("status") != APPROVED: sys.exit(f"'{APPROVED}' 상태가 아닙니다(현재: {it.get('status')}). 영주 승인 뒤에만 게시합니다.")
    us = urls(pid)
    for u in us:
        if not public_ok(u): sys.exit(f"공개 URL 이 아직 안 열림: {u}")
    cap = caption(it)
    kind = it.get("kind", kind) if kind == "auto" else kind
    if kind == "auto":
        kind = "carousel" if len(us) > 1 else ("reel" if us[0].endswith(".mp4") else "image")
    print(f"종류 {kind} · 파일 {len(us)}개\n--- 캡션 ---\n{cap}\n-----------")
    if not yes and input("게시할까요? (yes/no) ").strip().lower() != "yes":   # --yes 는 사람이 승인한 게시에만
        sys.exit("취소")
    if kind == "image":
        c = api("POST", f"{uid}/media", tok, image_url=us[0], caption=cap)
    elif kind == "reel":
        c = api("POST", f"{uid}/media", tok, media_type="REELS", video_url=us[0], caption=cap, share_to_feed="true")
    elif kind == "story":
        k = "video_url" if us[0].endswith(".mp4") else "image_url"
        c = api("POST", f"{uid}/media", tok, media_type="STORIES", **{k: us[0]})
    elif kind == "carousel":
        ch = []
        for u in us[:10]:
            cc = api("POST", f"{uid}/media", tok, is_carousel_item="true",
                     **({"media_type": "VIDEO", "video_url": u} if u.endswith(".mp4") else {"image_url": u}))
            ready(cc["id"], tok); ch.append(cc["id"])
        c = api("POST", f"{uid}/media", tok, media_type="CAROUSEL", children=",".join(ch), caption=cap)
    else:
        sys.exit("kind: auto/image/reel/story/carousel")
    ready(c["id"], tok)
    for attempt in range(8):   # 캐러셀은 FINISHED 직후에도 9007(아직 준비 안 됨)이 잠깐 나온다 → 기다렸다 다시
        try:
            mid = api("POST", f"{uid}/media_publish", tok, _raise=True, creation_id=c["id"])["id"]
            break
        except ApiError as e:
            if '"code":9007' not in str(e) or attempt == 7:
                sys.exit(str(e))
            print(f"  게시 준비 대기(9007) — {15 * (attempt + 1)}초 뒤 다시"); time.sleep(15 * (attempt + 1))
    link = api("GET", mid, tok, fields="permalink").get("permalink", "")
    xs = items(); it = find(xs, pid)
    it["status"], it["url"] = DONE, link
    it["posted_at"] = time.strftime("%Y-%m-%d %H:%M")
    it["memo"] = (it.get("memo", "") + f" / API 게시 {time.strftime('%Y-%m-%d %H:%M')} media_id {mid}").strip(" /")
    save(xs)
    print(f"게시 완료: {link}\n→ 앱에서 게시물 ⋯ → 수정 → AI 레이블 켜기")


def unstage(pid, yes):
    d = STAGE / pid
    if d.exists() and (yes or input(f"{d} 삭제? (yes/no) ").strip().lower() == "yes"):
        shutil.rmtree(d); print("삭제함 — 커밋·푸시")


def check():
    tok, uid = env()
    print(json.dumps(api("GET", uid, tok, fields="id,username,media_count"), ensure_ascii=False))
    print("24h 쿼터:", json.dumps(api("GET", f"{uid}/content_publishing_limit", tok, fields="quota_usage,config").get("data"), ensure_ascii=False))
    try:   # 토큰 종류·만료·권한(토큰 값은 찍지 않는다)
        d = api("GET", "debug_token", tok, _raise=True, input_token=tok).get("data", {})
        print("토큰:", json.dumps({k: d.get(k) for k in ("type", "application", "expires_at", "data_access_expires_at", "is_valid", "scopes")}, ensure_ascii=False))
    except ApiError as ex:
        print("토큰 정보 못 읽음:", str(ex)[:200])


def stats(limit=40):
    """우리 계정 최근 게시물의 실제 반응 숫자를 data/insights.json 에 적는다(소재 분석용).
    인사이트 권한이 없으면 좋아요·댓글 수만 남긴다. 숫자는 API 가 준 값 그대로."""
    tok, uid = env()
    url2id = {x.get("url", "").rstrip("/"): x["id"] for x in items() if x.get("url")}
    media = api("GET", f"{uid}/media", tok, limit=limit,
                fields="id,media_type,media_product_type,permalink,timestamp,like_count,comments_count,caption").get("data", [])
    metrics = ["views", "reach", "saved", "shares", "total_interactions"]
    out, note = [], ""
    for m in media:
        row = {"ledger_id": url2id.get((m.get("permalink") or "").rstrip("/"), ""), "permalink": m.get("permalink"),
               "type": m.get("media_product_type") or m.get("media_type"), "timestamp": m.get("timestamp"),
               "likes": m.get("like_count"), "comments": m.get("comments_count"),
               "caption_head": (m.get("caption") or "").split("\n")[0][:60]}
        # 진단용: 피드 공유 여부·영상 주소가 내려오는지(저작권 표시가 붙으면 media_url 이 빠진다)·광고 가능 여부
        for fields in ("is_shared_to_feed,is_comment_enabled,media_url,thumbnail_url,boost_eligibility_info",
                       "is_shared_to_feed,is_comment_enabled,media_url,thumbnail_url"):
            try:
                x = api("GET", m["id"], tok, _raise=True, fields=fields)
                row["shared_to_feed"] = x.get("is_shared_to_feed"); row["comment_enabled"] = x.get("is_comment_enabled")
                row["has_media_url"] = bool(x.get("media_url")); row["has_thumbnail"] = bool(x.get("thumbnail_url"))
                if "boost_eligibility_info" in x:
                    row["boost"] = x["boost_eligibility_info"]
                break
            except ApiError as ex:
                note = note or str(ex)[:200]
        if row["type"] == "REELS":   # 릴스 전용: 평균 시청 시간·총 시청 시간(ms)
            for k in ("ig_reels_avg_watch_time", "ig_reels_video_view_total_time"):
                try:
                    r = api("GET", f"{m['id']}/insights", tok, _raise=True, metric=k)
                    for d in r.get("data", []):
                        v = d.get("values") or [{}]
                        row[d["name"]] = v[0].get("value", d.get("total_value", {}).get("value"))
                except ApiError as ex:
                    note = note or str(ex)[:200]
        try:
            r = api("GET", f"{m['id']}/insights", tok, _raise=True, metric=",".join(metrics))
            for d in r.get("data", []):
                v = d.get("values") or [{}]
                row[d["name"]] = v[0].get("value", d.get("total_value", {}).get("value"))
        except ApiError:
            for k in metrics:  # 한꺼번에 안 되면 하나씩(지원 안 하는 지표는 건너뜀)
                try:
                    r = api("GET", f"{m['id']}/insights", tok, _raise=True, metric=k)
                    for d in r.get("data", []):
                        v = d.get("values") or [{}]
                        row[d["name"]] = v[0].get("value", d.get("total_value", {}).get("value"))
                except ApiError as ex:
                    note = note or str(ex)[:200]
        out.append(row)
    f = ROOT / "data" / "insights.json"
    f.write_text(json.dumps({"fetched_at": time.strftime("%Y-%m-%d %H:%M"), "note": note, "media": out},
                            ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{f.relative_to(ROOT)}: {len(out)}개" + (f" (인사이트 일부 없음: {note})" if note else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="c", required=True)
    sp.add_parser("check"); sp.add_parser("stats")
    nx = sp.add_parser("next"); nx.add_argument("--kind", default=None); nx.add_argument("--min-gap-hours", type=float, default=0)
    ap_ = sp.add_parser("approve"); ap_.add_argument("id"); ap_.add_argument("--note", default="")
    s = sp.add_parser("stage"); s.add_argument("id"); s.add_argument("--ratio", default=CFG.get("default_ratio", "4:5"))
    w = sp.add_parser("wait"); w.add_argument("id")
    p = sp.add_parser("post"); p.add_argument("id"); p.add_argument("--kind", default="auto"); p.add_argument("--yes", action="store_true")
    u = sp.add_parser("unstage"); u.add_argument("id"); u.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    {"check": check, "stats": stats, "next": lambda: next_id(a.kind, a.min_gap_hours), "approve": lambda: approve(a.id, a.note),
     "stage": lambda: stage(a.id, None if a.ratio == "none" else a.ratio), "wait": lambda: wait(a.id),
     "post": lambda: post(a.id, a.kind, a.yes), "unstage": lambda: unstage(a.id, a.yes)}[a.c]()
