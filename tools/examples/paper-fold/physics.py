# 종이 접기 두께 계산: t_n = 0.1 mm * 2^n  (정수 연산으로 정확히)
import json
T0=1e-4  # m
refs={'person':1.75,'burj':828.0,'everest':8849.0,'iss':400e3,'moon':384400e3,'sun':149.6e9}
rows=[]
for n in range(0,52):
    h=T0*2**n; rows.append((n,h))
def first(x): return next(n for n,h in rows if h>=x)
for k,v in refs.items(): print(f"{k:8s} {v:>14.4g} m -> first fold {first(v)}  ({rows[first(v)][1]:.6g} m), prev {rows[first(v)-1][1]:.6g}")
for n in (7,12,14,23,27,32,41,42,51): print(n, rows[n][1])
json.dump({'h':[h for _,h in rows]},open('folds.json','w'))
