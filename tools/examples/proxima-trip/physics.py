"""가장 가까운 별(프록시마 센타우리)까지 이동 시간.
거리 4.2465 광년(Gaia DR3 시차 768.07 mas → 1.3020 pc). 1 ly = 9,460,730,472,580.8 km(IAU, 율리우스년 기준).
속도: 걷기 5 km/h, 자동차 100 km/h, 여객기 900 km/h, 보이저1호 17.0 km/s(태양 기준), 파커 태양 탐사선 최고 191.7 km/s(2024-12-24 근일점, NASA), 빛.
1년 = 365.25일."""
import json
LY_KM=9_460_730_472_580.8
D_LY=4.2465
D=D_LY*LY_KM
HYR=365.25*24
V=[("Walking","5 km/h",5.0),("Car","100 km/h",100.0),("Airliner","900 km/h",900.0),
   ("Voyager 1","61,200 km/h",17.0*3600),("Parker Solar Probe","692,000 km/h · fastest ever",191.7*3600),("Light","1.08 billion km/h",299_792.458*3600)]
out=[]
for n,lab,kmh in V:
    yr=D/kmh/HYR
    # 독립 검증: 광년 단위로 (빛 속도 대비 비율) 계산 → 년 = 거리(ly) / (v/c)
    yr2=D_LY/(kmh/(299_792.458*3600))
    assert abs(yr-yr2)/yr<1e-6, (n,yr,yr2)
    out.append(dict(name=n,label=lab,kmh=kmh,years=yr,frac_c=kmh/(299_792.458*3600)))
for o in out: print(f"{o['name']:20s} {o['years']:>14,.1f} yr  {o['frac_c']*100:.5f}% c  lifetimes(80y) {o['years']/80:,.0f}")
json.dump(dict(dist_km=D,dist_ly=D_LY,V=out),open('data.json','w'),indent=1)
