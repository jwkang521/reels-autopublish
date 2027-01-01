"""털공: 접선 벡터장의 영점(가르마)을 세고 지수 합이 항상 2인지 확인. 화면의 장과 같은 식."""
import json, math, numpy as np
A=lambda p:np.stack([p[...,2],0*p[...,0],-p[...,0]],-1)                       # 세로축 둘레: 가마 2개
P=np.array([0,1.,0]); a=np.array([1.,0,0])
B=lambda p:(1-p@P)[...,None]*a+(p@a)[...,None]*(P-p)                          # 가마 1개(겹친 영점)
def sph(t,f): return np.stack([np.sin(t)*np.sin(f),np.cos(t),np.sin(t)*np.cos(f)],-1)
def index(F,c,r):                                                            # 점 c 둘레 작은 원에서 감김수
    c=c/np.linalg.norm(c); h=np.array([1.,0,0]) if abs(c[0])<.9 else np.array([0,0,1.]); e1=np.cross(c,h); e1/=np.linalg.norm(e1); e2=np.cross(c,e1)
    s=np.linspace(0,2*np.pi,4001); q=math.cos(r)*c+math.sin(r)*(np.cos(s)[:,None]*e1+np.sin(s)[:,None]*e2); v=F(q); u=np.unwrap(np.arctan2(v@e2,v@e1)); return round((u[-1]-u[0])/(2*np.pi))
T,Fv=np.meshgrid(np.linspace(.002,np.pi-.002,900),np.linspace(0,2*np.pi,1800,endpoint=False),indexing='ij'); G=sph(T,Fv); res={}
for s in (0,.25,.5,.75,1):
    F=lambda p,s=s:(1-s)*A(p)+s*B(p); v=F(G); assert np.abs((v*G).sum(-1)).max()<1e-12; n=np.linalg.norm(v,axis=-1)
    Z=[]
    for i in np.argsort(n.ravel())[:4000]:
        if n.ravel()[i]>.02: break
        p=G.reshape(-1,3)[i]
        if all(np.linalg.norm(p-z)>.25 for z in Z): Z.append(p)
    I=[index(F,z,.12) for z in Z]; print('blend',s,'zeros',[np.round(z,2).tolist() for z in Z],'index',I,'sum',sum(I)); assert sum(I)==2
# 무작위로 만든 매끄러운 바람장 20개도 반드시 영점이 있고 합은 2
rg=np.random.default_rng(0)
t=np.linspace(0,2*np.pi,400,endpoint=False); ok=0
for k in range(20):
    M=rg.standard_normal((6,3,3)); c=rg.standard_normal(3)
    def F(p): 
        w=c+p@M[0]+(p@M[1])*(p@M[2])*.5+np.sin(p@M[3]); return w-(w*p).sum(-1,keepdims=True)*p
    g=sph(*np.meshgrid((np.arange(200)+.5)*np.pi/200,(np.arange(400)+.5)*2*np.pi/400,indexing='ij')); v=F(g); n=np.linalg.norm(v,axis=-1).ravel(); best=9
    for i in n.argsort()[:3000:300]:                                         # 여러 출발점에서 영점 찾기
        p=g.reshape(-1,3)[i]
        for _ in range(600):
            d=rg.standard_normal((100,3))*np.linalg.norm(F(p))*.5+p; d/=np.linalg.norm(d,axis=1,keepdims=True); m=np.linalg.norm(F(d),axis=1); q=m.argmin()
            if m[q]<np.linalg.norm(F(p)): p=d[q]
        best=min(best,np.linalg.norm(F(p)))
        if best<1e-6: break
    ok+=best<1e-6
print('random winds with an exactly calm point:',ok,'/20'); assert ok==20
# 해안선(Natural Earth 110m, map-lies 예제와 같은 자료)은 지구 장면의 배경
m=json.load(open('../map-lies/data.json')); json.dump(dict(land=[[[round(a,1),round(b,1)] for a,b in q[::2]] for q in m['land'] if len(q)>14]),open('data.json','w'))
