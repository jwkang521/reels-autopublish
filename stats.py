#!/usr/bin/env python3
"""읽기 전용 성과 조회: 유튜브 채널 전체 영상(공개 상태·예약·조회수·메타)과 인스타 미디어. 아무것도 바꾸지 않음."""
import os, json, requests
from publish import yt_token, ig_host, GV

def yt():
    h = {"Authorization": f"Bearer {yt_token()}"}
    g = lambda p, **q: requests.get(f"https://www.googleapis.com/youtube/v3/{p}", headers=h, params=q, timeout=30).json()
    r0 = g("videos", part="snippet,status,statistics,contentDetails", id="Qf9r2N3pTo8,dz-nzq9td_o,0xRQTJa-_Sg,5mgoBuZzpXM")
    print("## VIDEOS-BY-ID", json.dumps(r0, ensure_ascii=False)[:6000])
    print("## TOKENINFO", requests.get("https://oauth2.googleapis.com/tokeninfo", params={"access_token": h["Authorization"][7:]}, timeout=30).json().get("scope"))
    c0 = g("channels", part="snippet,statistics,contentDetails,status,brandingSettings", mine="true")
    if "items" not in c0: print("## CHANNEL-ERR", json.dumps(c0)[:800])
    ch = g("channels", part="snippet,statistics,contentDetails,status,brandingSettings", mine="true")["items"][0]
    print("## CHANNEL", json.dumps({k: ch[k] for k in ("statistics", "status")}, ensure_ascii=False))
    print("   title:", ch["snippet"]["title"], "| country:", ch["snippet"].get("country"), "| customUrl:", ch["snippet"].get("customUrl"),
          "| published:", ch["snippet"]["publishedAt"], "| keywords:", ch.get("brandingSettings", {}).get("channel", {}).get("keywords"))
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        r = g("playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": tok} if tok else {}))
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        tok = r.get("nextPageToken")
        if not tok: break
    v = g("videos", part="snippet,status,statistics,contentDetails,processingDetails", id=",".join(ids))
    for it in v.get("items", []):
        s, st, sn = it["status"], it.get("statistics", {}), it["snippet"]
        print(json.dumps({"id": it["id"], "title": sn["title"], "published": sn["publishedAt"],
            "privacy": s["privacyStatus"], "publishAt": s.get("publishAt"), "upload": s.get("uploadStatus"),
            "reject": s.get("rejectionReason"), "embeddable": s.get("embeddable"), "kids": s.get("madeForKids"),
            "views": st.get("viewCount"), "likes": st.get("likeCount"), "comments": st.get("commentCount"),
            "dur": it["contentDetails"]["duration"], "dim": it["contentDetails"].get("dimension"),
            "def": it["contentDetails"].get("definition"), "region": it["contentDetails"].get("regionRestriction"),
            "proc": it.get("processingDetails", {}).get("processingStatus"), "cat": sn.get("categoryId"),
            "lang": sn.get("defaultLanguage"), "audioLang": sn.get("defaultAudioLanguage"),
            "tags": sn.get("tags"), "desc": sn.get("description")}, ensure_ascii=False))

def ig():
    uid, tok = os.environ["IG_USER_ID"], os.environ["IG_ACCESS_TOKEN"]
    g = lambda p, **q: requests.get(f"https://{ig_host()}/{GV}/{p}", params={"access_token": tok, **q}, timeout=30).json()
    print("## IG ACCOUNT", json.dumps(g(uid, fields="username,followers_count,media_count"), ensure_ascii=False))
    for m in g(f"{uid}/media", fields="id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count").get("data", []):
        print(json.dumps(m, ensure_ascii=False))
        print("   insights:", json.dumps(g(f"{m['id']}/insights", metric="views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time"), ensure_ascii=False)[:1500])

if __name__ == "__main__":
    for f in (yt, ig):
        try: f()
        except Exception as e: print("!!", f.__name__, repr(e)[:500])
