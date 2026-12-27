"""지도의 거짓말. Natural Earth(퍼블릭 도메인, world-atlas@2 npm) 국경으로 구면 넓이, 메르카토르·Equal Earth 투영 왜곡을 계산.
사용: python3 physics.py <countries-50m.json> <land-110m.json>"""
import json, sys, numpy as np
C,L=[json.load(open(p)) for p in sys.argv[1:3]]
def arcs(T):
    s,t=T['transform']['scale'],T['transform']['translate'];return [np.cumsum(np.array(a,float),0)*s+t for a in T['arcs']]
def ring(A,ids): 
    o=[]
    for i in ids:
        a=A[i] if i>=0 else A[~i][::-1]; o+=list(a if not o else a[1:])
    return np.array(o)
def rings(A,g): return [ring(A,r) for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]) for r in p]
AF="Algeria,Angola,Benin,Botswana,Burkina Faso,Burundi,Cabo Verde,Cameroon,Central African Rep.,Chad,Comoros,Congo,Côte d'Ivoire,Dem. Rep. Congo,Djibouti,Egypt,Eq. Guinea,Eritrea,eSwatini,Ethiopia,Gabon,Gambia,Ghana,Guinea,Guinea-Bissau,Kenya,Lesotho,Liberia,Libya,Madagascar,Malawi,Mali,Mauritania,Mauritius,Morocco,Mozambique,Namibia,Niger,Nigeria,Rwanda,São Tomé and Principe,Senegal,Seychelles,Sierra Leone,Somalia,Somaliland,South Africa,S. Sudan,Sudan,Tanzania,Togo,Tunisia,Uganda,W. Sahara,Zambia,Zimbabwe".split(',')
A=arcs(C);G={g['properties']['name']:g for g in C['objects']['countries']['geometries']}
miss=[n for n in AF if n not in G];print('missing',miss);assert not miss
RE=6371.0072
def area(r):                                      # 구면 넓이(등적 원통: ∮ sinφ dλ)
    lo,la=np.radians(r).T; d=np.diff(lo); return RE**2*(d*(np.sin(la[1:])+np.sin(la[:-1]))/2).sum()
gl=rings(A,G['Greenland']);af=[r for n in AF for r in rings(A,G[n])]
ag=abs(sum(map(area,gl)));aa=abs(sum(map(area,af)));print('Greenland %.3f M, Africa %.2f M km², ratio %.2f'%(ag/1e6,aa/1e6,aa/ag))
assert abs(ag/2.166e6-1)<.03 and abs(aa/30.37e6-1)<.03 and 13.5<aa/ag<14.5
mer=lambda lo,la:(lo,np.log(np.tan(np.pi/4+la/2)))
def ee(lo,la):
    a1,a2,a3,a4=1.340264,-.081106,.000893,.003796;th=np.arcsin(np.sqrt(3)/2*np.sin(la));t2=th*th;t6=t2**3
    return 2*np.sqrt(3)*lo*np.cos(th)/(3*(9*a4*t6*t2+7*a3*t6+3*a2*t2+a1)),th*(a4*t6*t2+a3*t6+a2*t2+a1)
def parea(f,r): x,y=f(*np.radians(r).T);return (np.diff(x)*(y[1:]+y[:-1])/2).sum()
mr=abs(sum(parea(mer,r) for r in af))/abs(sum(parea(mer,r) for r in gl));er=abs(sum(parea(ee,r) for r in af))/abs(sum(parea(ee,r) for r in gl))
print('Mercator ratio %.2f, Equal Earth ratio %.2f'%(mr,er));assert abs(er/(aa/ag)-1)<.01
# 독립 검증: 그린란드 구면 넓이 몬테카를로
R=np.random.default_rng(1);n=60000;lo=R.uniform(-75,-10,n);s=R.uniform(np.sin(np.radians(59)),np.sin(np.radians(84)),n);la=np.degrees(np.arcsin(s));ins=np.zeros(n,bool)
for r in gl:
    x,y=r.T
    for i in range(len(x)-1):
        m=((y[i]>la)!=(y[i+1]>la));ins[m]^=lo[m]<(x[i+1]-x[i])*(la[m]-y[i])/(y[i+1]-y[i])+x[i]
mc=ins.mean()*RE**2*np.radians(65)*(np.sin(np.radians(84))-np.sin(np.radians(59)));print('Monte Carlo Greenland %.3f'%(mc/1e6));assert abs(mc/ag-1)<.02
def tis(f,lo,la,e=1e-5):                           # 국소 원이 찌그러지는 비율
    lo,la=np.radians([lo,la]);p=np.array(f(lo,la));J=np.array([(np.array(f(lo+e/np.cos(la),la))-p)/e,(np.array(f(lo,la+e))-p)/e]).T;s=np.linalg.svd(J)[1];return s[0]/s[1],s[0]*s[1]
b=tis(ee,20,0)[1]
for q in [(20,0),(20,45),(-42,72),(100,72)]: k,ar=tis(ee,*q);print('Equal Earth',q,'squash %.2f area %.3f | Mercator area x%.1f'%(k,ar/b,tis(mer,*q)[1]));assert abs(ar/b-1)<1e-3
sq=tis(ee,-42,72)[0]
def thin(r,e):                                     # 화면용 간략화
    o=[r[0]]
    for p in r[1:-1]:
        if np.hypot(*(p-o[-1]))>e:o.append(p)
    return np.round(np.array(o+[r[-1]]),2).tolist()
LA=arcs(L);g=L['objects']['land'];g=g['geometries'][0] if 'geometries' in g else g
big=lambda rs,m:[r for r in rs if abs(area(r))>m]
json.dump(dict(land=[thin(r,.3) for r in rings(LA,g) if r[:,1].min()>-60],gl=[thin(r,.35) for r in big(gl,3000)],af=[thin(r,.4) for r in big(af,3000)],ratio=aa/ag,mr=mr,squash=sq),open('data.json','w'))
