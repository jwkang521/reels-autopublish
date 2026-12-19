"""동전 내기: 앞 +50%, 뒤 −40%, $100에서 100번. 1,000명 시뮬레이션(seed 고정) + 정확한 이항 계산 교차 검증."""
import json, math, random
from fractions import Fraction as F
N, FL = 1000, 100
# 정확값
EV = 100*1.05**FL                                   # 기댓값
med = 100*1.5**50*0.6**50                           # 앞 50번(중앙값)
kmin = min(k for k in range(FL+1) if 1.5**k*0.6**(FL-k) > 1)   # 본전 넘는 최소 앞면 수
p_lose = sum(math.comb(FL,k) for k in range(kmin))/2**FL
# 독립 검증: 기댓값을 이항 합으로 다시
EV2 = sum(math.comb(FL,k)*100*1.5**k*0.6**(FL-k) for k in range(FL+1))/2**FL
assert abs(EV2/EV-1) < 1e-9 and kmin == 56
R = random.Random(7)
paths=[]; 
for i in range(N):
    w=[100.0]
    for t in range(FL): w.append(w[-1]*(1.5 if R.random()<0.5 else 0.6))
    paths.append(w)
fin=sorted(p[-1] for p in paths)
mean=sum(fin)/N; smed=(fin[499]+fin[500])/2; lost=sum(f<100 for f in fin); rich=max(fin)
top10=sum(fin[-10:])/sum(fin)
logp=[[round(math.log10(max(v,1e-6)),3) for v in p] for p in paths]
meanpath=[sum(p[t] for p in paths)/N for t in range(FL+1)]
json.dump(dict(paths=logp,mean=mean,smed=smed,lost=lost,rich=rich,top10=top10,EV=EV,med=med,p_lose=p_lose,
  meanpath=[round(math.log10(v),3) for v in meanpath]),open('data.json','w'))
print(f"EV={EV:,.0f} med={med:.3f} kmin={kmin} P(lose)={p_lose:.4f}")
print(f"sim: mean={mean:,.0f} median={smed:.3f} lost={lost}/1000 richest={rich:,.0f} top10 share={top10:.3f} min={fin[0]:.2e}")
