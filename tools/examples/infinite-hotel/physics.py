"""힐베르트 호텔: 손님 n→n+1(1명 추가), n→2n 후 버스 승객 k→2k−1(무한 명 추가). 유한 구간에서 단사·전사 검사."""
import json, numpy as np
N=1_000_000
n=np.arange(1,N+1)
# 1명 추가: 기존 n→n+1, 새 손님→1 : 1..N+1 을 정확히 한 번씩
a=np.concatenate([[1],n+1]); assert np.array_equal(np.sort(a),np.arange(1,N+2))
# 무한 버스: 기존 n→2n, 승객 k→2k−1 : 1..2N 을 정확히 한 번씩
b=np.concatenate([2*n,2*n-1]); assert np.array_equal(np.sort(b),np.arange(1,2*N+1))
# 독립 검사(파이썬 집합)
s=set(); 
for k in range(1,10001): s.add(2*k); s.add(2*k-1)
assert s==set(range(1,20001))
json.dump(dict(N=N,checked=True),open('data.json','w'))
print('ok: n->n+1 and n->2n / k->2k-1 are bijections on first',N)
