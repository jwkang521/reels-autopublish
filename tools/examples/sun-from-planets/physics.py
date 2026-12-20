"""행성 거리에서 본 태양의 겉보기 크기와 밝기. 궤도 반장축(AU, NASA 행성 자료), 태양 반지름 695,700 km(IAU 공칭), 1 AU=149,597,870.7 km."""
import json, math
from decimal import Decimal as Dm, getcontext
getcontext().prec=40
AU=149_597_870.7; RS=695_700.0
P=[("Mercury",0.387098,'#b9a89a'),("Venus",0.723332,'#e8c98a'),("Earth",1.000001,'#4f8fe0'),("Mars",1.523679,'#c8643c'),
   ("Jupiter",5.2044,'#d8b48a'),("Saturn",9.5826,'#e6d3a0'),("Uranus",19.2184,'#9fdbe0'),("Neptune",30.110,'#4f6fe8')]
out=[]
for n,a,c in P:
    th=2*math.degrees(math.atan(RS/(a*AU)))
    # 독립 검증: 작은 각 근사(Decimal) 2R/d 라디안
    th2=float(2*Dm(RS)/(Dm(str(a))*Dm(str(AU)))*Dm(180)/Dm(str(math.pi)))
    assert abs(th-th2)/th<1e-4
    out.append(dict(name=n,au=a,deg=th,light=1/a**2,color=c))
E0=out[2]['deg']
for o in out: o['rel']=o['deg']/E0
# 밝기: 태양 -26.74등급, 보름달 -12.74등급(표준값) → 지구에서 태양/보름달 = 10^(0.4*14)
moon_ratio_earth=10**(0.4*14.0)
nep=out[-1]; nep_vs_moon=moon_ratio_earth/nep['au']**2
# 교차: 일사량 1361 W/m² / a² 
assert abs(1361/nep['au']**2 - 1.501)<0.01
json.dump(dict(P=out,nep_vs_moon=nep_vs_moon,moon_ratio_earth=moon_ratio_earth),open('data.json','w'),indent=1)
for o in out: print(f"{o['name']:8s} {o['au']:7.3f} AU  {o['deg']:.4f}°  x{o['rel']:.3f}  light {o['light']:.4f}")
print('Neptune sun vs full moon:',round(nep_vs_moon),' 1/a^2=1/',round(nep['au']**2,1))
