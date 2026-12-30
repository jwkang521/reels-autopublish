#!/usr/bin/env python3
"""읽기 전용: 후보 주제 영상의 채널 규모(공개 구독자 수)와 하노이 세부 각도별 수요."""
import json, re, base64, requests
from concurrent.futures import ThreadPoolExecutor
from research import UA, _initial, _walk, _txt
s = requests.Session(); s.headers.update(UA)
sp = lambda *b: base64.b64encode(bytes(b)).decode()
SP = {"ever": sp(8,3,18,4,16,1,24,3), "year": sp(8,3,18,6,8,5,16,1,24,3), "week": sp(8,3,18,6,8,3,16,1,24,3)}
J = [("tower of hanoi 4 pegs", "ever"), ("tower of hanoi four pegs frame stewart", "ever"), ("reve's puzzle", "ever"), ("tower of hanoi 20 discs", "year"), ("tower of hanoi explained math pattern", "year"),
     ("tower of hanoi solution", "year"), ("tower of hanoi", "year"), ("drill square hole", "week"), ("drill square hole", "year"), ("langton's ant", "year"), ("fourier circles drawing", "year")]
def get(a):
    q, k = a; h = s.get("https://www.youtube.com/results", params={"search_query": q, "sp": SP[k], "hl": "en", "gl": "US"}, timeout=30).text; out = {}
    for o in _walk(_initial(h, r"var ytInitialData") or {}):
        v = o.get("videoRenderer")
        if isinstance(v, dict) and "videoId" in v:
            m = re.match(r"([\d,]+) view", _txt(v.get("viewCountText")))
            cid = next((x["browseId"] for x in _walk(v.get("ownerText")) if "browseId" in x), "")
            if m: out[v["videoId"]] = [int(m[1].replace(",", "")), v["videoId"], _txt(v.get("lengthText")), _txt(v.get("publishedTimeText")), _txt(v.get("ownerText")), _txt(v.get("title")), cid]
    return q, k, sorted(out.values(), reverse=True)[:9]
def subs(c):
    h = s.get(f"https://www.youtube.com/channel/{c}", params={"hl": "en"}, timeout=30).text
    m = re.search(r'"([\d.]+[KMB]?) subscribers?"', h); n = re.search(r'"([\d.,]+[KM]?) videos?"', h); return c, (m and m[1]), (n and n[1])
with ThreadPoolExecutor(5) as ex:
    res = list(ex.map(get, J)); S = {c: (a, b) for c, a, b in ex.map(subs, {r[6] for _, _, rows in res for r in rows})}
for q, k, rows in res:
    print("QUERY", k, q)
    for r in rows: print("  ROW", json.dumps(r[:6] + list(S.get(r[6], ())), ensure_ascii=False))
