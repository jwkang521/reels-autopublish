#!/usr/bin/env python3
"""읽기 전용: 채널 공개 쇼츠 조회수 + 4~20분 유튜브 영상의 주제별 수요(검색결과의 공개 조회수)."""
import json, re, base64, requests, time
from concurrent.futures import ThreadPoolExecutor
from research import UA, _initial, _walk, _txt, _secs
s = requests.Session(); s.headers.update(UA)
CH = "UCaT1nvQjQvHPiGgKwUtG5QA"
for tab in ("shorts", "videos", "about"):
    r = s.get(f"https://www.youtube.com/channel/{CH}/{tab}", timeout=30)
    d = _initial(r.text, r"var ytInitialData") or {}
    if not d: print("NO-DATA", tab, r.status_code, len(r.text))
    if tab == "shorts":
        for o in _walk(d):
            v = o.get("shortsLockupViewModel")
            if v: print("SHORT", json.dumps([v.get("entityId"), v.get("overlayMetadata")], ensure_ascii=False)[:300])
    if tab == "videos":
        for o in _walk(d):
            if "videoRenderer" in o: print("VIDEO", _txt(o["videoRenderer"].get("title")), _txt(o["videoRenderer"].get("viewCountText")))
    if tab == "about":
        for o in _walk(d):
            if "aboutChannelViewModel" in o:
                a = o["aboutChannelViewModel"]; print("ABOUT", {k: a.get(k) for k in ("subscriberCountText", "viewCountText", "videoCountText")})
SP = {"ever": base64.b64encode(bytes([8,3,18,4,16,1,24,3])).decode(), "year": base64.b64encode(bytes([8,3,18,6,8,5,16,1,24,3])).decode()}
Q = ["tower of hanoi", "tower of hanoi 64 disks end of the world", "exponential growth explained", "wheat and chessboard problem", "folding paper 42 times moon",
     "double pendulum chaos", "chaos theory butterfly effect", "fourier series circles drawing", "0.999 repeating equals 1", "dragon curve paper folding",
     "52 factorial shuffle cards", "square wheel road", "reuleaux triangle drill square hole", "langton's ant", "hilbert hotel infinity"]
def job(a):
    q, k = a
    h = s.get("https://www.youtube.com/results", params={"search_query": q, "sp": SP[k], "hl": "en", "gl": "US"}, timeout=30).text
    out = {}
    for o in _walk(_initial(h, r"var ytInitialData") or {}):
        v = o.get("videoRenderer")
        if isinstance(v, dict) and "videoId" in v:
            m = re.match(r"([\d,]+) view", _txt(v.get("viewCountText")))
            if m: out[v["videoId"]] = [int(m[1].replace(",", "")), v["videoId"], _txt(v.get("lengthText")), _txt(v.get("publishedTimeText")), _txt(v.get("ownerText")), _txt(v.get("title"))]
    return q, k, sorted(out.values(), reverse=True)
with ThreadPoolExecutor(4) as ex:
    for q, k, rows in ex.map(job, [(q, k) for q in Q for k in SP]):
        print("QUERY", k, q, "n=", len(rows))
        for r in rows[:9]: print("  ROW", json.dumps(r, ensure_ascii=False))
