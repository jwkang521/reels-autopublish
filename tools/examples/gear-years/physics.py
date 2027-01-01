"""10:1 감속 톱니 20단. 모터 축 초당 1바퀴 → 마지막 톱니 한 바퀴 10^20초."""
import json
Y=365.25*86400; N=20; s=10**N; yr=s/Y; U=13.787e9
print('last turn yr',yr,'x universe',yr/U)
from fractions import Fraction as Q
r=Q(1)
for _ in range(N): r*=Q(8,80)         # 작은 톱니 8개 → 큰 톱니 80개
assert r==Q(1,10**20)
for n in range(1,N+1): print(n,10**n,'s',round(10**n/Y,3),'yr')
# 공룡 멸종(6,600만 년) 이후 마지막 톱니(반지름 5 cm) 가장자리 이동
import math
print('rim move since dinosaurs nm',2*math.pi*.05*66e6/yr*1e9,' one year pm',2*math.pi*.05/yr*1e12)
c=299792458; v=2*math.pi*.005*10**N; print('reverse: shaft rim (5 mm radius) m/s',v,'x c',v/c)
json.dump(dict(N=N),open('data.json','w'))
