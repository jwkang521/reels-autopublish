#!/usr/bin/env python3
"""인스타 계정 분석용 읽기 전용 조회(게시·변경 없음). 공개 저장소 로그라 댓글 작성자는 출력하지 않는다."""
import os, json, requests
from publish import ig_host, GV

uid, tok = os.environ["IG_USER_ID"].strip(), os.environ["IG_ACCESS_TOKEN"].strip()

def g(path, **q):
    r = requests.get(f"https://{ig_host()}/{GV}/{path}", params={"access_token": tok, **q}, timeout=30)
    try: return r.json()
    except ValueError: return {"error": {"message": f"HTTP {r.status_code}"}}

def show(tag, j): print("##", tag, json.dumps(j, ensure_ascii=False)[:2500])

me = g(uid, fields="username,name,biography,website,profile_picture_url,followers_count,follows_count,media_count")
me["profile_picture_url"] = bool(me.get("profile_picture_url")); show("ACCOUNT", me)
show("PERMS", [p["permission"] for p in g("me/permissions").get("data", []) if p.get("status") == "granted"])
for name, q in {
    "follower_count": dict(metric="follower_count", period="day"),
    "totals": dict(metric="reach,views,profile_views,accounts_engaged,follows_and_unfollows", period="day", metric_type="total_value"),
}.items(): show("ACCOUNT-INSIGHTS " + name, g(f"{uid}/insights", **q))

bd = g(uid, fields=f"business_discovery.username({me.get('username')}){{followers_count,media_count,media.limit(50){{permalink,view_count,like_count,comments_count,timestamp}}}}")
show("DISCOVERY-ERR", bd.get("error"))
views = {m["permalink"]: m.get("view_count") for m in bd.get("business_discovery", {}).get("media", {}).get("data", [])}

media = g(f"{uid}/media", fields="id,permalink,timestamp,media_product_type,caption,like_count,comments_count,is_shared_to_feed", limit=50)
show("MEDIA-ERR", media.get("error"))
for i, m in enumerate(media.get("data", [])):
    cs = g(f"{m['id']}/comments", fields="text,username,like_count", limit=50).get("data", [])
    others = [c.get("text", "")[:120] for c in cs if c.get("username") != me.get("username")]
    print("MEDIA", json.dumps(dict(t=m["timestamp"], url=m["permalink"], type=m.get("media_product_type"), likes=m.get("like_count"),
          comments=m.get("comments_count"), views=views.get(m["permalink"]), feed=m.get("is_shared_to_feed"),
          cap=(m.get("caption") or "")[:70], others=others), ensure_ascii=False))
    if i < 2 or media_ok:
        r = g(f"{m['id']}/insights", metric="views,reach,saved,shares,ig_reels_avg_watch_time,reels_skip_rate")
        media_ok = "data" in r
        print("   INS", json.dumps({x["name"]: x["values"][0]["value"] for x in r["data"]} if media_ok else r)[:500])
# 재조회 2026-12-29
# rerun-tag 2027-01-01
