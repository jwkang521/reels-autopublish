"""괴물 파도: 무릎 높이(30 cm) 파도 100개의 선형 중첩. 깊은 바다 분산 ω²=gk, 방향 퍼짐 ±40°. 한 점·한 순간에만 마루가 겹친다."""
import json, numpy as np
g=9.81; N=100; a=0.15; R=np.random.default_rng(7)
P=np.linspace(9,18,N)*(1+R.uniform(-.004,.004,N)); w=2*np.pi/P; k=w*w/g; d=np.radians(R.uniform(-40,40,N))
def h(x,y,t): return (a*np.cos(k*np.cos(d)*np.asarray(x)[...,None]+k*np.sin(d)*np.asarray(y)[...,None]-w*np.asarray(t)[...,None])).sum(-1)
crest=float(h(0,0,0)); T=np.arange(-300,300.01,.1); H=h(np.zeros_like(T),np.zeros_like(T),T)
Hs=4*np.sqrt((a*a/2)*N); steep=float((a*k).sum())
print('crest',crest,'m, each wave',2*a,'m tall; Hs(random)',Hs,'steepness Σak',steep)
tr=max(0,-H[(T>-10)&(T<10)].min()); over=T[H>10]; print('trough beside',tr,'height',crest+tr,'time above 10 m',over.max()-over.min() if len(over) else 0,'s')
far=np.abs(T)>60; print('max |h| more than 60 s away',np.abs(H[far]).max())
assert abs(crest-N*a)<1e-9 and steep<.44            # 부서짐 한계(스토크스 ak=0.443) 아래
# 독립 검증 1: 파동마다 따로 더하기, 2: 무작위 위상 해면의 유의파고
assert abs(sum(a*np.cos(w[i]*3.3) for i in range(N))-float(h(0,0,3.3)))<1e-9
ph=R.uniform(0,2*np.pi,N); tt=np.arange(0,40000,.7); z=sum(a*np.cos(w[i]*tt+ph[i]) for i in range(N)); print('Hs from random phases',4*z.std(),'its max crest',z.max()); assert abs(4*z.std()/Hs-1)<.05
json.dump(dict(a=a,k=k.tolist(),w=w.tolist(),d=d.tolist(),crest=crest,Hs=Hs,calm=float(np.abs(H[far]).max()),T10=float(over.max()-over.min())),open('data.json','w'))
