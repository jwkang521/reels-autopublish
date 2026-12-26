"""100 m 거리를 실제 속도로 지나가기. ISS 속도는 고도 420 km 원궤도에서 계산(약 7.66 km/s), 지구 공전 평균 29.78 km/s."""
import json, math
GM=398600.4418; v=math.sqrt(GM/(6371+420)); T=2*math.pi*(6371+420)/v/60
earth=2*math.pi*149597870.7/(365.25636*86400); vis=math.sqrt(132712440018/149597870.7)   # 독립 두 식
print('iss',v,'period min',T,'earth',earth,vis,'ratio',earth/v); assert abs(earth-vis)<.02 and 92<T<94
S=dict(car=100/3.6,jet=900/3.6,bullet=900.,iss=v*1000)
print({k:100/x for k,x in S.items()},'per frame m',{k:x/30 for k,x in S.items()}); print('25 s km',earth*25)
print('200배 느리게 정거장이 지나는 동안: 차',S['car']*100/S['iss'],'m, 비행기',S['jet']*100/S['iss'],'m')
json.dump(dict(v=S,earth=earth),open('data.json','w'))
