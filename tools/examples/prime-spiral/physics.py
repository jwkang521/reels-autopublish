"""소수 나선: 소수 p를 극좌표 (r=p, θ=p 라디안)에 찍는다. 값 계산과 검증만 여기서 한다."""
import numpy as np, json, math
N=1_050_000
s=np.ones(N+1,bool); s[:2]=False
for i in range(2,int(N**.5)+1):
    if s[i]: s[i*i::i]=False
P=np.nonzero(s)[0]
# 검증
assert list(P[:10])==[2,3,5,7,11,13,17,19,23,29]
assert (P<=1_000_000).sum()==78498   # π(10^6) 알려진 값
from math import gcd, tau
v={}
v['pi_1e6']=int((P<=1_000_000).sum())
v['turns_6']=6/tau; v['turns_44']=44/tau; v['turns_710']=710/tau
v['drift_44_rad_per_step']=44-7*tau; v['drift_710_rad_per_step']=710-113*tau
v['phi44']=sum(1 for r in range(44) if gcd(r,44)==1)
v['phi710']=sum(1 for r in range(710) if gcd(r,710)==1)
big=P[P>71]
v['prime_res44']=len(set((big%44).tolist())); v['prime_res710']=len(set((big[big<=1_000_000]%710).tolist()))
v['prime_res6']=sorted(set((big%6).tolist()))
v['355_113']=355/113-math.pi
print(json.dumps(v,indent=1))
json.dump({'primes':P.tolist(),'verify':v},open('data.json','w'))
