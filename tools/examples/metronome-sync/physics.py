"""메트로놈 100개. Pantaleone(2002) 모형: 미끄러지는 받침대를 공유하는 판데르폴 진자. 받침대를 고정(결합 0)하면 동기화하지 않는지 확인."""
import json, numpy as np
N=100; MU=.01; TH0=.39; OM=2*np.pi*104/60*1.04       # 208 bpm = 왕복 104회/분, 45도 진폭 보정
def sim(b,T,seed,dt=.02,every=1.0,rk=True):
    R=np.random.default_rng(seed); w=1+.01*R.uniform(-1,1,N); p=R.random(N)*2*np.pi
    th=.78*np.cos(p); v=-.78*np.sin(p); B=b/N
    def acc(th,v):
        c,s=np.cos(th),np.sin(th); F=-w**2*s-MU*((th/TH0)**2-1)*v
        A=-B*((c*F).sum()-(s*v*v).sum())/(1-B*(c*c).sum()); return F-A*c
    def der(y): return np.concatenate([y[N:],acc(y[:N],y[N:])])
    y=np.concatenate([th,v]); n=int(T*OM/dt); st=max(1,int(round(every*OM/dt))); out=[]
    for i in range(n+1):
        if i%st==0: out.append((i*dt/OM,y.copy()))
        if rk: a=der(y);bb=der(y+dt/2*a);c=der(y+dt/2*bb);d=der(y+dt*c);y=y+dt/6*(a+2*bb+2*c+d)
        else: v2=y[N:]+dt/2*acc(y[:N],y[N:]);q=y[:N]+dt*v2;y=np.concatenate([q,v2+dt/2*acc(q,v2)])
    t=np.array([o[0] for o in out]);Y=np.array([o[1] for o in out]);ph=np.arctan2(-Y[:,N:],Y[:,:N]);r=np.abs(np.exp(1j*ph).mean(1))
    return t,ph,np.hypot(Y[:,:N],Y[:,N:]),r
res={}
for s in range(1,6):
    f=sim(.1,120,s);x=sim(0,120,s);print('seed',s,'free floor: r start %.2f, 60 s %.3f, 120 s %.3f | bolted: max %.2f, end %.2f'%(f[3][0],f[3][60],f[3][-1],x[3].max(),x[3][-1]))
    assert f[3][-1]>.98 and x[3].max()<.45; res[s]=(f,x)
# 고정 받침대 1시간(적분 간격을 넓혀도 결합이 없어 각자 독립)
l=sim(0,3600,1,dt=.08,every=5.0);print('bolted 1 hour: max r %.2f, last %.2f'%(l[3].max(),l[3][-1]));assert l[3].max()<.5
# 독립 검증: 다른 적분기
c=sim(.1,120,1,dt=.005,rk=False);print('other integrator r end',c[3][-1]);assert c[3][-1]>.98
f,x=res[1]
def pack(q,T): # 빠른 박자(평균 진동수)를 뺀 느린 위상
    t,ph,A,r=q; ph=np.unwrap(ph,axis=0); W=np.polyfit(t[len(t)//2:],ph[len(t)//2:].mean(1),1)[0]
    s=ph-W*t[:,None]; return dict(t=np.round(t[:T],3).tolist(),p=np.round(s[:T],3).tolist(),A=np.round(A[:T],3).tolist(),r=np.round(r[:T],3).tolist(),W=float(W))
F,X=pack(f,121),pack(x,121); print('beat per min',F['W']/np.pi*60)
json.dump(dict(free=F,bolt=X,hour=dict(p=np.round(l[1][-1],3).tolist(),A=np.round(l[2][-1],3).tolist(),r=float(l[3][-1]))),open('data.json','w'))
