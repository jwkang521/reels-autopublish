"""지구를 모래알 1 mm로 줄인 세계. 지구 지름 12,742 km, 달 384,400 km, 1 AU 149,597,870.7 km, 해왕성 30.07 AU,
1광년 9,460,730,472,580.8 km, 프록시마 4.2465광년(Gaia DR3), 빛 299,792.458 km/s.
지도 점: Natural Earth 110m 육지(공개 도메인, npm world-atlas land-110m.json, 인자로 경로), 1.5° 격자. 원은 뉴욕 중심 대권 거리."""
import json,math,sys
E_=12742.0; LY=9_460_730_472_580.8; AU=149_597_870.7; C=299792.458
mm=lambda km:km/E_
r=dict(moon_mm=mm(384400),sun_m=mm(AU)/1e3,sun_d_mm=mm(1_391_400),nep_m=mm(30.07*AU)/1e3,ly_km=mm(LY)/1e6,prox_km=mm(4.2465*LY)/1e6,c_mm_s=mm(C))
# 독립 검증: 축소판 빛이 1년(365.25일) 동안 간 거리 = 축소판 1광년
assert abs(r['c_mm_s']*365.25*86400/1e6-r['ly_km'])<1e-6
# 독립 검증: 빛이 태양까지 499초
assert abs(r['sun_m']*1000/r['c_mm_s']-499.0)<0.1
def hav(a,b):
    (p,l),(q,m)=[tuple(map(math.radians,x)) for x in (a,b)]
    return 2*6371*math.asin(math.sqrt(math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin((m-l)/2)**2))
r['ny_slc_km']=hav((40.713,-74.006),(40.761,-111.891))
print({k:round(v,3) for k,v in r.items()})
assert abs(r['ny_slc_km']-r['prox_km'])/r['prox_km']<0.05
topo=json.load(open(sys.argv[1])); sc,tl=topo['transform']['scale'],topo['transform']['translate']
arcs=[]
for a in topo['arcs']:
    x=y=0; o=[]
    for dx,dy in a: x+=dx; y+=dy; o.append((x*sc[0]+tl[0],y*sc[1]+tl[1]))
    arcs.append(o)
def ring(ids):
    o=[]
    for i in ids: a=arcs[i] if i>=0 else arcs[~i][::-1]; o+=a if not o else a[1:]
    return o
rings=[]
def walk(g):
    if g['type']=='GeometryCollection': [walk(q) for q in g['geometries']]
    elif g['type']=='Polygon': rings.extend(ring(q) for q in g['arcs'])
    elif g['type']=='MultiPolygon': rings.extend(ring(q) for p in g['arcs'] for q in p)
walk(topo['objects']['land'])
def land(x,y):
    c=False
    for q in rings:
        for (x1,y1),(x2,y2) in zip(q,q[1:]):
            if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
r['map']=[[-127.5+1.5*i,24+1.2*j] for i in range(43) for j in range(23) if land(-127.5+1.5*i,24+1.2*j)]
def dest(brg,km,p=math.radians(40.713),l=math.radians(-74.006)):
    d,b=km/6371,math.radians(brg); q=math.asin(math.sin(p)*math.cos(d)+math.cos(p)*math.sin(d)*math.cos(b))
    return [round(math.degrees(l+math.atan2(math.sin(b)*math.sin(d)*math.cos(p),math.cos(d)-math.sin(p)*math.sin(q))),2),round(math.degrees(q),2)]
r['ringLY']=[dest(b,r['ly_km']) for b in range(0,361,5)]
r['ringPX']=[dest(b,r['prox_km']) for b in range(225,316,2)]
json.dump(r,open('data.json','w'),indent=1)
