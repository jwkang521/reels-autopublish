"""시간 지연: 우주선 시계 1년 동안 지구 시계 = γ년 (등속 순항, 가감속 무시). GPS 위성 시계 하루 차이(특수+일반 상대론)."""
import json, math
from decimal import Decimal as Dm, getcontext
getcontext().prec=40
c=299_792_458.0
V=[0.5,0.9,0.99,0.9999,0.999999]
g=lambda b:1/math.sqrt(1-b*b)
G=[g(b) for b in V]
# 독립 검증: Decimal
for b,x in zip(V,G):
    y=1/(1-Dm(str(b))**2).sqrt(); assert abs(float(y)-x)/x<1e-9
# GPS: 궤도 반지름 26,560 km(반장축), GM 지구 3.986004418e14, 지표 반지름 6,371 km(평균). 지구 자전 무시 근사.
GM=3.986004418e14; r=26_560e3; RE=6_371e3; day=86400
v=math.sqrt(GM/r)
sr=-v*v/(2*c*c)*day*1e6
gr=GM/(c*c)*(1/RE-1/r)*day*1e6
net=sr+gr; km=net*1e-6*c/1e3
assert 37<net<40   # 문헌값 약 +38 µs/일
d=dict(V=V,G=G,gps=dict(v=v,sr=sr,gr=gr,net=net,km=km))
json.dump(d,open('data.json','w'),indent=1)
print([f"{b}: {x:.4f}" for b,x in zip(V,G)]); print(f"GPS v={v:.0f} m/s SR={sr:.2f} GR={gr:.2f} net={net:.2f} µs/day -> {km:.1f} km")
