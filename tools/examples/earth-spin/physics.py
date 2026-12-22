"""적도에서 몸무게가 0이 되는 자전 주기. 겉보기 중력 = GM/R² − ω²R.
GM=3.986004418e14, 적도 반지름 6,378,137 m(WGS84), 현재 자전 주기 86,164.1 s(항성일). 지구 모양이 그대로라고 가정(실제로는 부풀고 부서짐).
육지 점: Natural Earth 110m(공개 도메인, npm world-atlas land-110m.json) → 3° 격자. 인자로 topojson 경로."""
import json,sys,math
GM,R,T0=3.986004418e14,6378137.0,86164.1
g=GM/R**2
w=lambda T:g-(2*math.pi/T)**2*R
Tc=2*math.pi*math.sqrt(R**3/GM)
# 독립 검증 1: w(T)=0 이분법, 2: 지표 원궤도 속도로 한 바퀴 도는 시간
lo,hi=3600.0,86164.0
for _ in range(80):
    m=(lo+hi)/2
    if w(m)<0: lo=m
    else: hi=m
assert abs(lo-Tc)<1e-3
v=math.sqrt(GM/R); assert abs(2*math.pi*R/v-Tc)<1e-6
rel=lambda T:w(T)/w(T0)
vnow=2*math.pi*R/T0
print(f"Tc={Tc:.1f}s={Tc/60:.2f}min v={v:.0f} m/s={v*3.6:.0f} km/h now={vnow*3.6:.0f} km/h ratio={T0/Tc:.2f}")
for h in (12,6,3,2): print(h,'h → 70 kg reads',round(70*rel(h*3600),1))
topo=json.load(open(sys.argv[1])); tr=topo['transform']; sc,tl=tr['scale'],tr['translate']
arcs=[]
for a in topo['arcs']:
    x=y=0; o=[]
    for dx,dy in a: x+=dx; y+=dy; o.append((x*sc[0]+tl[0],y*sc[1]+tl[1]))
    arcs.append(o)
def ring(ids):
    o=[]
    for i in ids:
        a=arcs[i] if i>=0 else arcs[~i][::-1]; o+=a if not o else a[1:]
    return o
polys=[]
def walk(gm):
    if gm['type']=='GeometryCollection': [walk(q) for q in gm['geometries']]
    elif gm['type']=='Polygon': polys.append([ring(r) for r in gm['arcs']])
    elif gm['type']=='MultiPolygon': polys.extend([ring(r) for r in p] for p in gm['arcs'])
walk(topo['objects']['land'])
def inside(x,y,r):
    c=False
    for (x1,y1),(x2,y2) in zip(r,r[1:]):
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
land=[]; lat=-87.0
while lat<=87:
    n=max(1,round(360*math.cos(math.radians(lat))/3))
    for i in range(n):
        lon=-180+360*(i+.5)/n
        if any(sum(inside(lon,lat,r) for r in p)%2 for p in polys): land.append([round(lon,1),lat])
    lat+=3
print('land dots',len(land))
json.dump(dict(Tc=Tc,T0=T0,v_kmh=v*3.6,now_kmh=vnow*3.6,g=g,land=land),open('data.json','w'))
