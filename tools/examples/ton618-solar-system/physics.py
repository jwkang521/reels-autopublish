"""TON 618 을 태양 자리에 놓으면 사건의 지평선(슈바르츠실트 반지름)은 어디까지?
질량 추정 4.07e10 태양질량(Ge et al. 2019, 추정치·불확실성 큼). Rs = 2GM/c².
GM☉ = 1.32712440018e20 m³/s² (IAU), c = 299,792,458 m/s, 1 AU = 1.495978707e11 m.
행성 궤도 반장축(AU): NASA. 보이저 1호 약 170 AU(2026년 말, 근사). 적색편이 z=2.219 → 되돌아본 시간(Planck 2018: H0=67.7, Ωm=0.31)."""
import json, math
GMS=1.32712440018e20; C=299_792_458.0; AU=1.495978707e11
M=4.07e10
Rs=2*GMS*M/C**2; Rs_au=Rs/AU
# 독립 검증: 태양 슈바르츠실트 반지름 2.953 km(교과서 값) × 질량
assert abs(Rs/1e3 - 2.95325*M)/(Rs/1e3) < 1e-3
light_days=Rs/C/86400
NEP=30.07
P=[("Mercury",0.387),("Venus",0.723),("Earth",1.0),("Mars",1.524),("Jupiter",5.204),("Saturn",9.583),("Uranus",19.19),("Neptune",30.07)]
# 되돌아본 시간 적분 t = ∫_0^z dz' / ((1+z') H(z'))
H0=67.7e3/3.0856775814913673e22; Om=0.31; OL=1-Om
z=2.219; N=200000; s=0
for i in range(N):
    zz=(i+0.5)*z/N; s+=1/((1+zz)*H0*math.sqrt(Om*(1+zz)**3+OL))
lb=s*z/N/3.15576e7/1e9
print(f"Rs = {Rs:.4e} m = {Rs_au:.1f} AU = {Rs_au/NEP:.1f}x Neptune orbit; light center->edge {light_days:.2f} days; lookback {lb:.2f} Gyr")
json.dump(dict(Rs_au=Rs_au,nep=NEP,ratio=Rs_au/NEP,light_days=light_days,voyager=170,lookback=lb,P=[dict(name=n,a=a) for n,a in P]),open('data.json','w'),indent=1)
