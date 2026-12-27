"""지구–달 사이에 행성 7개를 넣기. NASA 행성 평균 반지름·달 거리(평균 384,400 / 원지점 약 405,500 / 근지점 약 363,300 km). 표면~표면 틈 기준."""
import json
R=dict(Jupiter=69911,Saturn=58232,Uranus=25362,Neptune=24622,Venus=6051.8,Mars=3389.5,Mercury=2439.7); Re,Rm=6371.0,1737.4
gap=lambda d:d-Re-Rm
S=2*sum(R.values()); g=gap(384400)
no=S-2*R['Mercury']
print('sum',S,'gap',g,'short',S-g,'w/o Mercury left',g-no,'apogee left',gap(405500)-S,'perigee short',S-gap(363300))
assert no<g<S<gap(405500)
# 독립 검증: 하나씩 쌓아 올린 끝 위치
y=Re
for r in sorted(R.values(),reverse=True): y+=2*r
assert abs((y-(384400-Rm))-(S-g))<1e-6
yr=(S-g)*1e3/0.038; assert abs((S-g)*1e5/3.8-yr)<1; print('years until average gap fits at 3.8 cm/yr',yr)   # 달 후퇴 속도 약 3.8 cm/년(NASA 레이저 거리 측정)
polar=dict(Jupiter=66854,Saturn=54364,Uranus=24973,Neptune=24341,Venus=6051.8,Mars=3376.2,Mercury=2438.3); print('pole-to-pole sum',2*sum(polar.values()),'left',g-2*sum(polar.values()))
json.dump(dict(R=R,Re=Re,Rm=Rm,mean=384400,apo=405500,left_apo=gap(405500)-S,short=S-g,years=yr),open('data.json','w'))
