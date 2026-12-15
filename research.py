#!/usr/bin/env python3
"""주제 조회수 조사: 최근 N개월 안에 올라온 영상 중 조회수 기준 이상인 것을 찾아 JSON으로 저장.

조회수·게시일은 유튜브가 직접 주는 값만 기록한다(추정 없음).
  - YT_API_KEY 가 있으면 YouTube Data API v3 (search.list + videos.list) 사용 → 가장 안정적.
  - 없으면 유튜브 검색 페이지를 읽어 후보를 모으고, 각 영상 페이지의 정확한 viewCount·publishDate 로 확인.

사용: python3 research.py --out research/latest.json [--months 12] [--min-views 1000000] [--q "검색어" ...]
"""
import argparse, json, os, re, sys, time, datetime as dt
import requests

DEFAULT_Q = [
    "math shorts", "physics shorts", "math paradox", "geometry puzzle", "optical illusion math",
    "probability puzzle", "physics experiment satisfying", "fractal zoom", "exponential growth shorts",
    "engineering mechanism satisfying", "science simulation", "math magic trick", "chaos theory",
    "infinity paradox", "pendulum physics", "domino chain reaction physics",
]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+1; SOCS=CAI"}

def iso_dur(s):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m: return None
    d, h, mi, se = (int(x or 0) for x in m.groups()); return d * 86400 + h * 3600 + mi * 60 + se

def via_api(key, queries, after):
    ids, seen_q = {}, {}
    for q in queries:
        r = requests.get("https://www.googleapis.com/youtube/v3/search", timeout=30, params=dict(
            key=key, part="id", type="video", q=q, order="viewCount", maxResults=50,
            publishedAfter=after.strftime("%Y-%m-%dT%H:%M:%SZ"), videoDuration="short", relevanceLanguage="en"))
        if r.status_code != 200: print("search 실패", q, r.status_code, r.text[:300]); continue
        for it in r.json().get("items", []):
            v = it["id"]["videoId"]; ids.setdefault(v, q)
    out, vids = [], list(ids)
    for i in range(0, len(vids), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=30, params=dict(
            key=key, part="snippet,statistics,contentDetails", id=",".join(vids[i:i + 50])))
        r.raise_for_status()
        for v in r.json().get("items", []):
            s = v["snippet"]; st = v.get("statistics", {})
            out.append(dict(id=v["id"], url=f"https://www.youtube.com/shorts/{v['id']}", title=s["title"],
                            channel=s["channelTitle"], published=s["publishedAt"][:10],
                            views=int(st.get("viewCount", 0)), likes=int(st.get("likeCount", 0) or 0),
                            seconds=iso_dur(v["contentDetails"]["duration"]), query=ids[v["id"]], source="youtube-data-api"))
    return out

def _initial(html, name):
    m = re.search(name + r"\s*=\s*(\{.+?\});\s*(?:var |</script>)", html, re.S)
    return json.loads(m.group(1)) if m else None

def _walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from _walk(v)
    elif isinstance(o, list):
        for v in o: yield from _walk(v)

def via_scrape(queries, after):
    s = requests.Session(); s.headers.update(UA); ids = {}
    for q in queries:
        # sp=EgIQAQ%3D%3D: 영상만. 검색 결과 + 쇼츠 선반 모두에서 id 수집
        try: html = s.get("https://www.youtube.com/results", params={"search_query": q + " #shorts", "sp": "EgIQAQ=="}, timeout=30).text
        except Exception as e: print("검색 실패", q, e); continue
        data = _initial(html, r"var ytInitialData") or {}
        for o in _walk(data):
            v = o.get("videoId") or ((o.get("onTap") or {}).get("innertubeCommand", {}).get("reelWatchEndpoint", {}) or {}).get("videoId")
            if isinstance(v, str) and len(v) == 11: ids.setdefault(v, q)
        time.sleep(1.5)
    print("후보 영상", len(ids)); out = []
    for v, q in list(ids.items())[:250]:
        try: html = s.get(f"https://www.youtube.com/watch?v={v}", timeout=30).text
        except Exception as e: print("영상 실패", v, e); continue
        pr = _initial(html, r"var ytInitialPlayerResponse")
        if not pr or "videoDetails" not in pr:
            if "confirm you" in html: print("유튜브가 봇 확인을 요구함 → YT_API_KEY 사용 권장"); break
            continue
        vd = pr["videoDetails"]; mf = pr.get("microformat", {}).get("playerMicroformatRenderer", {})
        out.append(dict(id=v, url=f"https://www.youtube.com/shorts/{v}", title=vd.get("title"), channel=vd.get("author"),
                        published=(mf.get("publishDate") or "")[:10], views=int(vd.get("viewCount") or 0),
                        seconds=int(vd.get("lengthSeconds") or 0), query=q, source="youtube-watch-page"))
        time.sleep(0.7)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True)
    ap.add_argument("--months", type=int, default=12); ap.add_argument("--min-views", type=int, default=1_000_000)
    ap.add_argument("--max-seconds", type=int, default=180); ap.add_argument("--q", nargs="*")
    a = ap.parse_args()
    queries = [x for x in (a.q or []) if x.strip()] or DEFAULT_Q
    now = dt.datetime.now(dt.timezone.utc); after = now - dt.timedelta(days=round(a.months * 30.44))
    key = os.environ.get("YT_API_KEY", "").strip()
    rows = via_api(key, queries, after) if key else via_scrape(queries, after)
    hits = [r for r in rows if r["views"] >= a.min_views and r["published"] and r["published"] >= after.strftime("%Y-%m-%d")
            and (r.get("seconds") or 0) <= a.max_seconds]
    hits.sort(key=lambda r: -r["views"])
    res = dict(generated=now.strftime("%Y-%m-%dT%H:%M:%SZ"), method="api" if key else "scrape", queries=queries,
               published_after=after.strftime("%Y-%m-%d"), min_views=a.min_views, checked=len(rows), hits=hits)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(res, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(f"확인 {len(rows)}편 → 기준 통과 {len(hits)}편 ({res['method']})")
    for r in hits[:40]: print(f"{r['views']:>12,}  {r['published']}  {r['seconds']}s  {r['title'][:70]}  [{r['channel']}]")
    if not rows: sys.exit(1)
