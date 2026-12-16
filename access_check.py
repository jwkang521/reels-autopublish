#!/usr/bin/env python3
"""통계 읽기 권한 점검(읽기 전용, 게시·변경 없음): 유튜브 토큰 범위·Analytics 조회, 인스타 권한·릴스 인사이트."""
import os, json, datetime, requests
from publish import yt_token, ig_host, GV

def yt():
    tok = yt_token()
    print("## YT 토큰 범위:", requests.get("https://oauth2.googleapis.com/tokeninfo", params={"access_token": tok}, timeout=30).json().get("scope"))
    h = {"Authorization": f"Bearer {tok}"}
    c = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=h, params={"part": "statistics", "mine": "true"}, timeout=30)
    print("## YT 채널 조회(youtube.readonly):", c.status_code, c.text[:300] if not c.ok else json.dumps(c.json()["items"][0]["statistics"]))
    end = datetime.date.today(); start = end - datetime.timedelta(days=30)
    a = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=h, timeout=30, params={
        "ids": "channel==MINE", "startDate": str(start), "endDate": str(end), "dimensions": "video", "sort": "-views", "maxResults": 10,
        "metrics": "views,engagedViews,averageViewDuration,averageViewPercentage,likes,shares,subscribersGained"})
    print("## YT Analytics(yt-analytics.readonly):", a.status_code, a.text[:1500])

def ig():
    uid, tok = os.environ["IG_USER_ID"].strip(), os.environ["IG_ACCESS_TOKEN"].strip()
    g = lambda p, **q: requests.get(f"https://{ig_host()}/{GV}/{p}", params={"access_token": tok, **q}, timeout=30)
    p = g("me/permissions")
    print("## IG 권한:", ", ".join(x["permission"] for x in p.json().get("data", []) if x.get("status") == "granted") if p.ok else p.text[:300])
    media = g(f"{uid}/media", fields="id,permalink,timestamp", limit=3).json().get("data", [])
    for m in media:
        for metrics in ("views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time", "reels_skip_rate"):
            r = g(f"{m['id']}/insights", metric=metrics)
            print("## IG 인사이트", m["permalink"], metrics.split(",")[0], r.status_code, r.text[:800])

if __name__ == "__main__":
    for f in (yt, ig):
        try: f()
        except Exception as e: print("!!", f.__name__, repr(e)[:500])
