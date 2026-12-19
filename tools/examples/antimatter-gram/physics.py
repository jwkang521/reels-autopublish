"""반물질 0.125 g + 같은 양의 물질 쌍소멸 에너지. E = (m_anti + m_matter) c^2 (전량 에너지 전환, 중성미자 손실 무시한 상한)."""
import json
from decimal import Decimal as Dm, getcontext
getcontext().prec=30
c=299_792_458                    # m/s (정의값)
m=0.125e-3                       # kg 반물질
E=2*m*c**2                       # 반물질 + 같은 질량의 물질
TNT_T=4.184e9                    # J / ton TNT (정의값)
GAS_L=34.2e6                     # J / L 가솔린 (저위발열량 근사, 출처마다 32~35)
TANK=50                          # L 승용차 연료탱크 가정
HIRO=15e3*TNT_T                  # 히로시마 약 15 kt (추정 13~18 kt)
AA=1.5*2.5*3600                  # J 알칼라인 AA 1.5V·2.5Ah 근사
kt=E/TNT_T/1e3
# 독립 검증: Decimal 로 다시
E2=Dm(2)*Dm('0.000125')*Dm(c)**2
assert abs(float(E2)-E)<1e3
assert abs(E-2.2469e13)/2.2469e13<1e-3
d=dict(E=E,kt=kt,tanks=E/(GAS_L*TANK),hiro=E/HIRO,aa=E/AA,tnt_same_mass=E/(m*4.184e6),
       homes_year=E/(10_500*3.6e6))  # 미국 가정 연평균 약 10,500 kWh (EIA 2022 10,791) 근사
json.dump(d,open('data.json','w'),indent=1)
for k,v in d.items(): print(k, f"{v:,.4g}")
