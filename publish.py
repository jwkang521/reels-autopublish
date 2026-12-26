#!/usr/bin/env python3
"""유튜브 쇼츠 · 인스타 릴스 업로더 (무료 공식 API만 사용, 의존성: requests, ffprobe)

안전장치(기본값):
  1) meta.json 의 "approved": true 가 없으면 어떤 플랫폼에도 올리지 않는다(사람 검수 게이트).
  2) --go 없이 실행하면 드라이런: 무엇을 올릴지만 출력하고 API는 호출하지 않는다.
  3) 유튜브 기본 공개 범위는 private. 공개하려면 meta.json 에서 직접 public/unlisted 또는 publishAt 지정.
  4) 인스타는 기본 일반 릴스로 올린다(2026-12-15 사용자 결정: 체험용 릴스는 팔로워 요건 미충족으로 거절됨). 체험용은 trial:"MANUAL".

명령:
  python3 publish.py check     <item_dir>              영상 규격·메타 검사
  python3 publish.py youtube   <item_dir> [--go]       유튜브 업로드
  python3 publish.py instagram <item_dir> [--go]       인스타 릴스 게시
  python3 publish.py ig-refresh                        인스타 장기 토큰 갱신(60일 만료 전)
  python3 publish.py stock                             비축 현황(유튜브 예약·인스타 대기열)·다음 빈 예약일(네트워크 없음)
  python3 publish.py ig-next [item] [--slot-guard]     인스타에 다음으로 올릴 항목(하루 2편, publishAt 순)
  python3 publish.py ig-limit                          인스타 24시간 게시 한도 사용량
  python3 publish.py ig-comment <item_dir> [--go]      게시된 릴스에 첫 댓글만 달기(게시 직후엔 자동)
  python3 publish.py ig-whoami                         토큰 계정·권한 확인(게시 안 함)

환경변수(비밀값, 절대 파일에 저장하지 말 것 → GitHub Secrets):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
  IG_USER_ID, IG_ACCESS_TOKEN
  IG_MODE = url(기본: Instagram 로그인, 공개 URL 필요) | resumable(페이스북 페이지 연결 계정, 파일 직접 업로드)
  GRAPH_VERSION (기본 v23.0)
"""
import re, json, os, sys, time, subprocess, pathlib
import requests

GV = os.environ.get("GRAPH_VERSION", "v23.0")

def die(msg): print("✗", msg); sys.exit(1)

def load(item):
    d = pathlib.Path(item); meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    video = d / meta.get("video", "video.mp4")
    if not video.exists(): die(f"영상 없음: {video}")
    return d, meta, video

def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,codec_name,r_frame_rate:format=duration,size", "-of", "json", str(video)],
        capture_output=True, text=True, check=True).stdout
    j = json.loads(out); s = j["streams"][0]; f = j["format"]
    return dict(w=s["width"], h=s["height"], codec=s["codec_name"], fps=s["r_frame_rate"],
                dur=float(f["duration"]), mb=int(f["size"]) / 1e6)

def check(item):
    d, meta, video = load(item); p = probe(video); errs = []
    if (p["w"], p["h"]) != (1080, 1920): errs.append(f"해상도 {p['w']}x{p['h']} (1080x1920 필요)")
    if p["codec"] != "h264": errs.append(f"코덱 {p['codec']} (h264 권장)")
    if not 3 <= p["dur"] <= 90: errs.append(f"길이 {p['dur']:.1f}s (릴스 3~90초 권장, 기획 15~30초)")
    if p["mb"] > 300: errs.append(f"용량 {p['mb']:.0f}MB (300MB 이하 권장)")
    yt = meta.get("youtube", {}); ig = meta.get("instagram", {})
    if yt and len(yt.get("title", "")) > 100: errs.append("유튜브 제목 100자 초과")
    if ig and len(ig.get("caption", "")) > 2200: errs.append("인스타 캡션 2200자 초과")
    if ig and ig.get("caption", "").count("#") > 30: errs.append("해시태그 30개 초과")
    print(f"• {video.name}: {p['w']}x{p['h']} {p['codec']} {p['fps']}fps {p['dur']:.1f}s {p['mb']:.1f}MB")
    print(f"• 검수 승인: {'예' if meta.get('approved') else '아니오 (approved:true 필요)'}")
    for e in errs: print("  ⚠", e)
    # 캡션 형식(2026-12-15 사용자 결정): 영어 캡션 → 빈 줄 → 한글 한 줄 → 빈 줄 → 해시태그. 게시는 막지 않고 알림만.
    if ig and not re.search("[\uac00-\ud7a3]", ig.get("caption", "")): print("  ⚠ 인스타 캡션에 한글 한 줄이 없습니다(영어 → 한글 한 줄 → 해시태그)")
    if ig and not ig.get("first_comment"): print("  ⚠ 인스타 첫 댓글(first_comment)이 없습니다: 주제별 소통·댓글 유도 질문, 영어 한 줄 + 한글 한 줄(2026-12-21 사용자 결정)")
    if ig and "friend who'd get it wrong" not in ig.get("caption", ""): print("  ⚠ 인스타 캡션에 공유 유도 문구(Send this to a friend who'd get it wrong 👀)가 없습니다")
    return d, meta, video, not errs

def gate(meta, go, what):
    if not meta.get("approved"): die("meta.json 에 \"approved\": true 가 없어 중단합니다(사람 검수 먼저).")
    if not go: print(f"[드라이런] {what} — 실제로 올리려면 --go 를 붙이세요."); sys.exit(0)

# ---------------- YouTube ----------------
def yt_token():
    env = {k: os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")}
    for k, v in env.items():
        if not v: die(f"{k} 비밀값이 비어 있습니다.")
    if not env["YT_CLIENT_ID"].endswith(".apps.googleusercontent.com"):
        print("  ⚠ YT_CLIENT_ID 형식이 '...apps.googleusercontent.com' 이 아닙니다(값이 바뀌어 들어갔을 수 있음).")
    r = requests.post("https://oauth2.googleapis.com/token", data=dict(
        client_id=env["YT_CLIENT_ID"], client_secret=env["YT_CLIENT_SECRET"],
        refresh_token=env["YT_REFRESH_TOKEN"], grant_type="refresh_token"), timeout=30)
    if r.status_code != 200:
        e = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"error": r.text[:200]}
        hint = {"invalid_client": "클라이언트 ID/보안 비밀이 틀렸거나 서로 다른 클라이언트의 값입니다.",
                "unauthorized_client": "refresh token이 이 클라이언트로 발급되지 않았습니다. OAuth Playground 톱니바퀴에서 'Use your own OAuth credentials'에 같은 ID/비밀을 넣고 다시 발급하세요.",
                "invalid_grant": "refresh token이 만료·취소됐거나 잘못 복사됐습니다(테스트 상태 7일 만료 포함). 다시 발급하세요."}
        die(f"Google 토큰 발급 실패 {r.status_code}: {e.get('error')} / {e.get('error_description', '')}\n  → {hint.get(e.get('error'), '')}")
    return r.json()["access_token"]

def published(d):
    p = pathlib.Path(d) / "published.json"
    return json.loads(p.read_text()) if p.exists() else {}

def youtube(item, go):
    if "youtube" in published(item) and not os.environ.get("FORCE"):
        print(f"• 이미 유튜브에 올라감({published(item)['youtube']['id']}) → 중복 업로드 안 함(FORCE=1 로 강제)"); return
    d, meta, video, ok = check(item)
    if not ok: die("규격 경고를 먼저 해결하세요.")
    y = meta["youtube"]; title = y["title"]
    desc = y.get("description", "")
    if "#shorts" not in (title + desc).lower(): desc = (desc + "\n\n#Shorts").strip()
    status = {"privacyStatus": y.get("privacy", "private"), "selfDeclaredMadeForKids": y.get("madeForKids", False),
              "containsSyntheticMedia": y.get("syntheticMedia", False)}
    if y.get("publishAt"): status.update(privacyStatus="private", publishAt=y["publishAt"])  # 예약 공개
    body = {"snippet": {"title": title, "description": desc, "tags": y.get("tags", []),
                        "categoryId": str(y.get("categoryId", 27)),  # 27=Education, 28=Science & Technology
                        "defaultLanguage": y.get("lang", "en")}, "status": status}
    gate(meta, go, f"YouTube: '{title}' / {status}")
    tok = yt_token(); size = video.stat().st_size
    init = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)}, json=body, timeout=60)
    if init.status_code >= 400:
        die(f"YouTube 업로드 시작 실패 {init.status_code}: {init.text[:800]}\n  → uploadLimitExceeded 면 채널 하루 업로드 한도 초과(다음 날 재시도, 채널 전화번호 인증 시 한도 상향)")
    url = init.headers["Location"]
    with open(video, "rb") as f:
        r = requests.put(url, data=f, headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"}, timeout=1800)
    if r.status_code >= 400: die(f"YouTube 업로드 실패 {r.status_code}: {r.text[:800]}")
    vid = r.json()["id"]
    print(f"✓ YouTube 업로드 완료: https://youtube.com/shorts/{vid} ({status['privacyStatus']})")
    record(d, "youtube", {"id": vid, "status": status})

# ---------------- Instagram ----------------
def ig_host():
    """토큰 종류로 자동 선택: Instagram 로그인 토큰(IG...)은 graph.instagram.com,
    Facebook/통합 로그인·시스템 사용자 토큰(EAA...)은 graph.facebook.com. IG_HOST로 강제 가능."""
    h = os.environ.get("IG_HOST", "").strip()
    if h: return h
    tok = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if os.environ.get("IG_MODE") == "resumable" or tok.startswith("EAA"): return "graph.facebook.com"
    return "graph.instagram.com"

def ig(method, path, **kw):
    r = requests.request(method, f"https://{ig_host()}/{GV}/{path}", timeout=120, **kw)
    if r.status_code >= 400: die(f"Instagram API {r.status_code}: {r.text}")
    return r.json()

FIRST_COMMENT = "Who got it right? 🙋 정답 맞힌 사람? 🐥"  # 예비 문구. 2026-12-21 사용자 결정: 편마다 meta.instagram.first_comment 에 주제별 소통·댓글 유도 질문을 넣는다

def ig_first_comment(d, meta, media_id, tok):
    """게시 직후 첫 댓글(instagram_manage_comments 권한 필요). 실패해도 게시는 성공으로 두고 경고만."""
    text = (meta.get("instagram") or {}).get("first_comment", FIRST_COMMENT)
    if not text: return
    r = requests.post(f"https://{ig_host()}/{GV}/{media_id}/comments", data={"message": text, "access_token": tok}, timeout=60)
    if r.status_code >= 400:
        print(f"  ⚠ 첫 댓글 실패 {r.status_code}: {r.text[:300]}\n  → 토큰에 instagram_manage_comments 권한이 있는지 확인"); return
    print(f"✓ 첫 댓글: {text}"); record(d, "instagram_comment", {"id": r.json().get("id"), "text": text})

def ig_comment(item, go):
    """이미 게시된 릴스에 첫 댓글만 달기(중복 방지)."""
    d = pathlib.Path(item); meta = json.loads((d / "meta.json").read_text(encoding="utf-8")); pub = published(item)
    if "instagram" not in pub: die("인스타에 아직 게시되지 않았습니다.")
    if "instagram_comment" in pub: print("• 이미 첫 댓글 있음"); return
    gate(meta, go, f"첫 댓글 → {pub['instagram'].get('permalink')}")
    ig_first_comment(d, meta, pub["instagram"]["id"], os.environ["IG_ACCESS_TOKEN"].strip())

def instagram(item, go):
    if "instagram" in published(item) and not os.environ.get("FORCE"):
        print("• 이미 인스타에 게시됨 → 중복 게시 안 함(FORCE=1 로 강제)"); return
    d, meta, video, ok = check(item)
    if not ok: die("규격 경고를 먼저 해결하세요.")
    g = meta["instagram"]; mode = os.environ.get("IG_MODE", "url")
    params = {"media_type": "REELS", "caption": g.get("caption", ""), "share_to_feed": str(g.get("share_to_feed", True)).lower()}
    trial = g.get("trial")  # None(일반 릴스, 기본) | MANUAL | SS_PERFORMANCE — 체험용은 팔로워 요건 있음
    if trial: params["trial_params"] = json.dumps({"graduation_strategy": trial})
    if g.get("cover_offset_ms") is not None: params["thumb_offset"] = str(g["cover_offset_ms"])
    if mode == "resumable": params["upload_type"] = "resumable"
    else:
        vurl = g.get("video_url") or os.environ.get("IG_VIDEO_URL")
        if not vurl: die("IG_MODE=url 에는 공개 video_url 이 필요합니다(meta.instagram.video_url 또는 IG_VIDEO_URL).")
        params["video_url"] = vurl
    gate(meta, go, f"Instagram({mode}): trial={trial} caption={params['caption'][:40]!r}...")
    uid, tok = os.environ["IG_USER_ID"].strip(), os.environ["IG_ACCESS_TOKEN"].strip()
    c = ig("POST", f"{uid}/media", data={**params, "access_token": tok}); cid = c["id"]
    if mode == "resumable":
        size = video.stat().st_size
        with open(video, "rb") as f:
            r = requests.post(f"https://rupload.facebook.com/ig-api-upload/{GV}/{cid}", data=f, timeout=1800,
                headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)})
        if r.status_code >= 400: die(f"rupload {r.status_code}: {r.text}")
    for _ in range(30):  # 최대 약 10분 대기
        s = ig("GET", cid, params={"fields": "status_code,status", "access_token": tok})
        print("  컨테이너 상태:", s.get("status_code"))
        if s.get("status_code") == "FINISHED": break
        if s.get("status_code") in ("ERROR", "EXPIRED"): die(f"처리 실패: {s}")
        time.sleep(20)
    else: die("처리 시간 초과")
    pub = ig("POST", f"{uid}/media_publish", data={"creation_id": cid, "access_token": tok})
    info = ig("GET", pub["id"], params={"fields": "permalink,media_product_type", "access_token": tok})
    print(f"✓ Instagram 게시 완료: {info.get('permalink')} ({'체험용 릴스' if trial else '일반 릴스'})")
    record(d, "instagram", {"id": pub["id"], "permalink": info.get("permalink"), "trial": trial})
    ig_first_comment(d, meta, pub["id"], tok)

def ig_refresh():
    r = requests.get("https://graph.instagram.com/refresh_access_token",
                     params={"grant_type": "ig_refresh_token", "access_token": os.environ["IG_ACCESS_TOKEN"]}, timeout=30)
    r.raise_for_status(); j = r.json()
    print("새 토큰 발급(만료까지 초):", j.get("expires_in"), "→ GitHub Secret IG_ACCESS_TOKEN 을 이 값으로 교체하세요.")
    print(j["access_token"])

def ig_whoami():
    """토큰·계정 ID 확인(게시 안 함)."""
    tok = os.environ["IG_ACCESS_TOKEN"].strip(); uid = os.environ.get("IG_USER_ID", "").strip() or "me"
    print("host:", ig_host())
    print(json.dumps(ig("GET", uid, params={"fields": "id,username,biography", "access_token": tok}), ensure_ascii=False))
    r = requests.get(f"https://{ig_host()}/{GV}/me/permissions", params={"access_token": tok}, timeout=30)
    if r.ok: print("권한:", ", ".join(p["permission"] for p in r.json().get("data", []) if p.get("status") == "granted"))
    t = requests.get(f"https://{ig_host()}/{GV}/{uid}/media", params={"fields": "permalink,like_count,comments_count,caption,timestamp", "limit": 50, "access_token": tok}, timeout=30)
    if t.ok:  # 자체 반응(좋아요+댓글) 순위: 다음 주제 고를 때 '터진' 영상 관련 주제 우선
        rows = sorted(t.json().get("data", []), key=lambda x: -(x.get("like_count", 0) + 3 * x.get("comments_count", 0)))
        for x in rows[:10]: print(f"반응 {x.get('like_count',0)}♥ {x.get('comments_count',0)}💬 {x.get('timestamp','')[:10]} {x.get('permalink')} {(x.get('caption') or '').splitlines()[0][:50]}")
    m = requests.get(f"https://{ig_host()}/{GV}/{uid}/media", params={"fields": "id", "limit": 1, "access_token": tok}, timeout=30)
    if m.ok and m.json().get("data"):  # 댓글 읽기 시험(쓰기 없음): 커뮤니티 활동 권한 확인
        c = requests.get(f"https://{ig_host()}/{GV}/{m.json()['data'][0]['id']}/comments", params={"fields": "text", "access_token": tok}, timeout=30)
        print("댓글 읽기:", "OK", len(c.json().get("data", [])), "개" if c.ok else f"실패 {c.status_code} {c.text[:200]}")

def ig_limit():
    j = ig("GET", f"{os.environ['IG_USER_ID']}/content_publishing_limit",
           params={"fields": "config,quota_usage", "access_token": os.environ["IG_ACCESS_TOKEN"]})
    print(json.dumps(j, ensure_ascii=False, indent=2))

def stock(root="queue"):
    """비축 현황(네트워크 없음): 예약일 순 목록, 오늘(UTC) 이후 남은 편수, 다음 빈 예약일."""
    import datetime as dt
    today = dt.datetime.now(dt.timezone.utc).date(); rows = []
    for m in sorted(pathlib.Path(root).glob("*/meta.json")):
        j = json.loads(m.read_text(encoding="utf-8")); pa = (j.get("youtube") or {}).get("publishAt")
        if not (j.get("approved") and pa): continue
        pub = published(m.parent)
        rows.append(dict(item=m.parent.name, date=pa[:10], yt=(pub.get("youtube") or {}).get("id"),
                         ig=bool(pub.get("instagram")), video=(m.parent / j.get("video", "video.mp4")).exists()))
    rows.sort(key=lambda r: r["date"])
    for r in rows: print(f"{r['date']}  {r['item']:<22} YT:{r['yt'] or '-':<12} IG:{'게시' if r['ig'] else '-'}")
    future = [r for r in rows if r["date"] > today.isoformat()]
    taken = {r["date"] for r in rows}; nxt = today + dt.timedelta(days=1)
    while nxt.isoformat() in taken: nxt += dt.timedelta(days=1)
    missing_yt = [r["item"] for r in rows if r["date"] >= today.isoformat() and not r["yt"]]
    igq = ig_queue(root); days = (len(igq) - IG_LOW_STOCK) / IG_PER_DAY
    summary = dict(today=today.isoformat(), stock_after_today=len(future), next_free_date=nxt.isoformat(),
                   needs_youtube_upload=missing_yt, ig_stock=len(igq),
                   ig_low_stock_in_days=max(0, days), ig_runs_out_in_days=len(igq) / IG_PER_DAY,
                   low_stock_alert=len(igq) <= IG_LOW_STOCK,
                   needs_production=today.isoformat() >= FIRST_BATCH_DATE and len(igq) <= BATCH_START_STOCK, new_batch=NEW_BATCH)
    print(json.dumps(summary, ensure_ascii=False)); return summary

IG_SLOT_HOURS_KST = (7, 14, 20)  # 예약 실행 허용 시간대(시작 시각부터 2시간, KST): 07:45 실행(08시 슬롯)·14:45(12/24·25 15시)·20:45(21시)
IG_PER_DAY = 2          # 인스타 하루 게시 수(2026-12-15 사용자 결정)
IG_LOW_STOCK = 5        # 인스타 미게시 편수가 이 값 이하면 사용자 알림 + 새 영상 10편 제작
NEW_BATCH = 10
FIRST_BATCH_DATE = "2026-12-19"  # 첫 10편 묶음 제작 시작일(사용자 결정)
BATCH_START_STOCK = 10           # 그 뒤 회차: 인스타 미게시 ≤10편(약 5일분)이면 다음 묶음 시작 → 소진 전 완료

def ig_queue(root="queue"):
    """인스타 대기열: approved, youtube.publishAt 있음, 아직 인스타 미게시 → instagram.queueAt(없으면 publishAt) 순."""
    # instagram.pinAt(UTC ISO): 그 시각(예약 실행이 15분 일찍 도는 것 감안해 30분 전)부터만 게시 가능, 가능해지면 맨 앞.
    # 크리스마스 편처럼 특정 날짜·시간에 올려야 하는 영상용(2026-12-16 사용자 결정).
    import datetime as dt
    now = dt.datetime.now(dt.timezone.utc); rows = []
    for m in pathlib.Path(root).glob("*/meta.json"):
        j = json.loads(m.read_text(encoding="utf-8")); pa = (j.get("youtube") or {}).get("publishAt")
        if not (j.get("approved") and pa and "instagram" not in published(m.parent)): continue
        pin = (j.get("instagram") or {}).get("pinAt")
        if pin:
            at = dt.datetime.fromisoformat(pin.replace("Z", "+00:00"))
            if now < at - dt.timedelta(minutes=30): continue
            rows.append(("0" + pin, str(m.parent))); continue
        # instagram.queueAt(UTC ISO, 선택): 유튜브 예약일과 다른 순서로 올릴 때 쓰는 순서값(이 시각에 고정되는 것은 아님, 2026-12-27 사용자 요청)
        rows.append(("1" + ((j.get("instagram") or {}).get("queueAt") or pa), str(m.parent)))
    return [d for _, d in sorted(rows)]

def ig_next(item="", slot_guard=False):
    """게시할 다음 항목 경로를 출력(없으면 빈 줄). slot_guard: 최근 5시간 안에 인스타 게시가 있으면 건너뜀(늦은 예약 실행·수동 보충과 겹침 방지)."""
    if item: print(f"queue/{item}" if not item.startswith("queue/") else item); return
    if slot_guard:
        import datetime as dt
        now = dt.datetime.now(dt.timezone.utc)
        kst = now + dt.timedelta(hours=9)  # 예약 실행이 몇 시간씩 늦게 도는 경우(12/16 05:25 KST 실행) 엉뚱한 시각 게시 방지
        if not any(h <= kst.hour < h + 2 for h in IG_SLOT_HOURS_KST):
            sys.stderr.write(f"슬롯 시간대 밖({kst:%H:%M} KST) → 건너뜀\n"); return
        for p in pathlib.Path("queue").glob("*/published.json"):
            at = (json.loads(p.read_text()).get("instagram") or {}).get("at")
            if at and (now - dt.datetime.fromisoformat(at.replace("Z", "+00:00"))).total_seconds() < 5 * 3600:
                print("", end=""); sys.stderr.write(f"최근 게시 있음({p.parent.name} {at}) → 이번 슬롯 건너뜀\n"); return
    q = ig_queue(); print(q[0] if q else "")

def record(d, platform, info):
    p = d / "published.json"; j = json.loads(p.read_text()) if p.exists() else {}
    j[platform] = {**info, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    p.write_text(json.dumps(j, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    a = sys.argv[1:]; go = "--go" in a; a = [x for x in a if x != "--go"]
    if not a: print(__doc__); sys.exit(0)
    cmd = a[0]
    if cmd == "check": check(a[1])
    elif cmd == "youtube": youtube(a[1], go)
    elif cmd == "instagram": instagram(a[1], go)
    elif cmd == "ig-refresh": ig_refresh()
    elif cmd == "ig-limit": ig_limit()
    elif cmd == "ig-whoami": ig_whoami()
    elif cmd == "ig-comment": ig_comment(a[1], go)
    elif cmd == "ig-next": ig_next(a[1] if len(a) > 1 and a[1] != "--slot-guard" else "", "--slot-guard" in sys.argv)
    elif cmd == "stock": stock(a[1] if len(a) > 1 else "queue")
    else: die(f"알 수 없는 명령 {cmd}")
