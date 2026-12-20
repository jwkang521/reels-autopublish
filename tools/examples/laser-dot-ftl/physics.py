"""달에 비친 레이저 점의 속도. 지구-달 평균거리 384,400 km, 달 지름 3,474.8 km, c=299,792.458 km/s.
손목 90°를 0.1초에 → ω=π/2/0.1 rad/s. 달 중심 부근 점 속도 ≈ ω·d (빔이 표면에 거의 수직)."""
import json, math
from decimal import Decimal as Dm, getcontext
getcontext().prec=40
c=299_792.458; d=384_400.0; Dmoon=3_474.8; Rearth=6_371.0
w=(math.pi/2)/0.1
v=w*d; mult=v/c
t_light=d/c                         # 지구→달 빛 시간
w_min=c/d; deg_min=math.degrees(w_min)   # 점이 빛보다 빨라지는 최소 각속도
t_dot=Dmoon/v; t_ph=Dmoon/c         # 달 지름 횡단 시간
# 독립 검증(Decimal, π는 40자리)
PI=Dm('3.141592653589793238462643383279502884197')
v2=PI/2/Dm('0.1')*Dm('384400'); assert abs(float(v2)-v)<1e-6
assert abs(float(Dm('3474.8')/Dm('299792.458'))*1e3-11.5907)<1e-3
D=dict(w=w,v=v,mult=mult,t_light=t_light,deg_min=deg_min,t_dot_ms=t_dot*1e3,t_ph_ms=t_ph*1e3,
       px_scale=1100/d, earth_px=2*Rearth*1100/d, moon_px=Dmoon*1100/d, slow=350)
json.dump(D,open('data.json','w'),indent=1)
print(f"v={v:,.0f} km/s = {mult:.2f}c ; light E→M {t_light:.3f}s ; min {deg_min:.1f}°/s ; cross dot {t_dot*1e3:.3f} ms vs light {t_ph*1e3:.2f} ms")
