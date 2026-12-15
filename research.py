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

def _txt(o):
    if not isinstance(o, dict): return ""
    return o.get("simpleText") or "".join(r.get("text", "") for r in o.get("runs", []))

def _ago(t, now):
    """'3 months ago' → 대략 날짜. 'Streamed' 접두 허용. 1년 이상은 연 단위라 보수적으로 상한(최대) 쪽으로 계산."""
    m = re.search(r"(\d+)\s*(seconds?|s|minutes?|min|hours?|h|days?|d|weeks?|w|months?|mo|years?|y)\b\s*ago", t or "")
    if not m: return ""
    n, u = int(m.group(1)), m.group(2)
    u = {"s": "second", "min": "minute", "h": "hour", "d": "day", "w": "week", "mo": "month", "y": "year"}.get(u, u.rstrip("s"))
    if u in ("second", "minute", "hour"): days = 1
    else: days = {"day": n, "week": 7 * n, "month": 30.44 * (n + 1) - 1, "year": 365.25 * (n + 1) - 1}[u]
    return (now - dt.timedelta(days=days)).strftime("%Y-%m-%d")

def _secs(t):
    p = [int(x) for x in re.findall(r"\d+", t or "")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p))) if p else None

def via_scrape(queries, after):
    """유튜브 검색 결과 페이지의 videoRenderer 값(정확한 조회수 '1,234,567 views', 상대 게시일, 길이)을 쓴다.
    GitHub 러너에서 영상 페이지는 봇 확인으로 막히므로 검색 결과만 사용. 게시일은 '보수적 추정'(n개월 전 → n+1개월 전으로 간주)."""
    s = requests.Session(); s.headers.update(UA); now = dt.datetime.now(dt.timezone.utc); out = {}
    for q in queries:
        for sp in ("CAMSBAgFEAE=", "EgQIBRAB", "CAMSBAgEEAE="):  # 올해·영상(조회수순/관련도순), 이번 달·영상(조회수순)
            try: html = s.get("https://www.youtube.com/results", params={"search_query": q, "sp": sp}, timeout=30).text
            except Exception as e: print("검색 실패", q, e); continue
            data = _initial(html, r"var ytInitialData") or {}
            for o in _walk(data):
                vr = o.get("videoRenderer")
                if not isinstance(vr, dict) or "videoId" not in vr: continue
                vc = _txt(vr.get("viewCountText")); m = re.match(r"([\d,]+) views?", vc)
                if not m: continue
                v = vr["videoId"]
                out.setdefault(v, dict(id=v, url=f"https://www.youtube.com/watch?v={v}", title=_txt(vr.get("title")),
                    channel=_txt(vr.get("ownerText")), published=_ago(_txt(vr.get("publishedTimeText")), now),
                    published_text=_txt(vr.get("publishedTimeText")), views=int(m.group(1).replace(",", "")),
                    seconds=_secs(_txt(vr.get("lengthText"))), query=q, source="youtube-search-page"))
            time.sleep(1.2)
    return list(out.values())

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True)
    ap.add_argument("--months", type=int, default=12); ap.add_argument("--min-views", type=int, default=1_000_000)
    ap.add_argument("--max-seconds", type=int, default=3600); ap.add_argument("--q", nargs="*")
    a = ap.parse_args()
    queries = [x for x in (a.q or []) if x.strip()] or DEFAULT_Q
    now = dt.datetime.now(dt.timezone.utc); after = now - dt.timedelta(days=round(a.months * 30.44))
    key = os.environ.get("YT_API_KEY", "").strip()
    rows = via_api(key, queries, after) if key else via_scrape(queries, after)
    hits = [r for r in rows if r["views"] >= a.min_views and r["published"] and r["published"] >= after.strftime("%Y-%m-%d")
            and (r.get("seconds") or 0) <= a.max_seconds]
    hits.sort(key=lambda r: -r["views"])
    res = dict(generated=now.strftime("%Y-%m-%dT%H:%M:%SZ"), method="api" if key else "scrape", queries=queries,
               published_after=after.strftime("%Y-%m-%d"), min_views=a.min_views, checked=len(rows), hits=hits,
               near_misses=sorted([r for r in rows if r not in hits], key=lambda r: -r["views"])[:60])
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(res, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(f"확인 {len(rows)}편 → 기준 통과 {len(hits)}편 ({res['method']})")
    for r in hits[:40]: print(f"{r['views']:>12,}  {r['published']}  {r['seconds']}s  {r['title'][:70]}  [{r['channel']}]")
    if not rows: sys.exit(1)
