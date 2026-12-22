"""바다 깊이(실제 비율)와 농구공 크기 지구.
챌린저 해연 10,935 m(±6, Greenaway et al. 2021), 평균 수심 3,682 m(Charette & Smith 2010, NOAA), 에베레스트 8,849 m(2020 측량),
타이타닉 약 3,800 m, 스쿠버 최고 332 m(Gabr 2014, 기네스), 유광층 200 m(NOAA). 지구 평균 지름 12,742 km, 농구공 지름 24 cm, 복사지 약 0.1 mm."""
import json
MAX,AVG,EV=10935,3682,8849
E_D=12_742_000.0; BALL=240.0   # m, mm
k=BALL/E_D                      # mm / m
mx,av=MAX*k,AVG*k
# 독립 검증: 축척 1:N 으로 나누기
N=E_D*1000/BALL
assert abs(mx-MAX*1000/N)<1e-9 and abs(av-AVG*1000/N)<1e-9
assert av<0.1<mx
spare=MAX-EV
assert spare==2086
print(f"scale 1:{N:,.0f}  deepest {mx:.3f} mm  average {av:.4f} mm  Everest spare {spare} m")
json.dump(dict(max=MAX,avg=AVG,everest=EV,titanic=3800,scuba=332,light=200,spare=spare,max_mm=mx,avg_mm=av),open('data.json','w'),indent=1)
