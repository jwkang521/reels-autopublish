"""생일 역설: 365일 균등 가정(2월 29일 제외). 정확한 확률(분수) + 시뮬레이션 교차 검증."""
from fractions import Fraction as F
import random, json, math
def p_exact(n):
    q=F(1)
    for i in range(n): q*=F(365-i,365)
    return 1-q
P=[float(p_exact(n)) for n in range(0,71)]
# 독립 검증: 로그합
for n in (23,70): assert abs(P[n]-(1-math.exp(sum(math.log((365-i)/365) for i in range(n)))))<1e-12
assert min(n for n in range(71) if P[n] > 0.5) == 23
R=random.Random(23)
sim=sum(len(set(R.randrange(365) for _ in range(23)))<23 for _ in range(200000))/200000
# 1,000개 방(각 23명) 화면용
rooms=[]
for _ in range(1000):
    b=[R.randrange(365) for _ in range(23)]; rooms.append(int(len(set(b))<23))
people=[R.randrange(365) for _ in range(70)]   # 화면의 한 방(70명까지) 무작위 생일
json.dump(dict(P=P,rooms=rooms,people=people,pairs23=23*22//2),open('data.json','w'))
print(f"P(10)={P[10]:.4f} P(23)={P[23]:.4f} P(30)={P[30]:.4f} P(50)={P[50]:.4f} P(70)={P[70]:.5f}; sim(200k rooms of 23)={sim:.4f}; screen 1000 rooms matched={sum(rooms)}")
# 화면 방에서 처음 겹치는 사람 수
seen=set()
for i,d in enumerate(people):
    if d in seen: print('screen room first match at person',i+1); break
    seen.add(d)
