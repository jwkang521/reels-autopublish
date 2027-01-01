"""직선으로만 움직이는 점들 = 반지름 절반인 원이 큰 원 안을 구름(투시 쌍). 두 방법 비교."""
import json, math
R=1; worst=0; wl=0
for N in (8,24):
  for k in range(2000):
    t=2*math.pi*k/2000
    for i in range(N):
        a=math.pi*i/N; s=R*math.cos(t-a); p=(s*math.cos(a),s*math.sin(a))          # 직선 왕복(단진동)
        phi=2*a-t; q=(R/2*math.cos(t)+R/2*math.cos(phi),R/2*math.sin(t)+R/2*math.sin(phi))  # 굴러가는 원 위의 점(자전은 반대 방향)
        worst=max(worst,math.hypot(p[0]-q[0],p[1]-q[1])); wl=max(wl,abs(p[0]*math.sin(a)-p[1]*math.cos(a)))
print('max diff',worst,'off-line',wl); assert worst<1e-12 and wl<1e-12
json.dump({},open('data.json','w'))
