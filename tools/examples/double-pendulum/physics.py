"""이중 진자 1,000개: 같은 질량·길이(1 m), g=9.81, 감쇠 없음. RK4 dt=1/3000 s.
시작 각 θ1=θ2=135° + k·(10⁻⁸)° (k=0..999). 검증: 에너지 보존, dt 절반 재계산과 비교."""
import numpy as np, json, base64
g=9.81; N=1000; FPS=30; TEND=26.0
def acc(th1,th2,w1,w2):
    d=th1-th2; den=3-np.cos(2*d)
    a1=(-3*g*np.sin(th1)-g*np.sin(th1-2*th2)-2*np.sin(d)*(w2*w2+w1*w1*np.cos(d)))/den
    a2=(2*np.sin(d)*(2*w1*w1+2*g*np.cos(th1)+w2*w2*np.cos(d)))/den
    return a1,a2
def energy(th1,th2,w1,w2):
    T=0.5*(2*w1**2+w2**2+2*w1*w2*np.cos(th1-th2)); V=-g*(2*np.cos(th1)+np.cos(th2)); return T+V
def run(dt_div):
    k=np.arange(N); th1=np.radians(135+k*1e-8); th2=th1.copy(); w1=np.zeros(N); w2=np.zeros(N)
    dt=1/(FPS*dt_div); out=[]; E0=energy(th1,th2,w1,w2)
    for f in range(int(TEND*FPS)+1):
        out.append(np.stack([th1,th2],1).copy())
        for _ in range(dt_div):
            s=(th1,th2,w1,w2)
            def F(s): a1,a2=acc(*s); return (s[2],s[3],a1,a2)
            k1=F(s); k2=F(tuple(x+dt/2*y for x,y in zip(s,k1))); k3=F(tuple(x+dt/2*y for x,y in zip(s,k2))); k4=F(tuple(x+dt*y for x,y in zip(s,k3)))
            th1,th2,w1,w2=(x+dt/6*(a+2*b+2*c+d) for x,a,b,c,d in zip(s,k1,k2,k3,k4))
    E1=energy(th1,th2,w1,w2)
    return np.array(out), np.max(np.abs(E1-E0)/np.abs(E0))
A,dE=run(100); B,_=run(200)
spread=A[:,:,0].max(1)-A[:,:,0].min(1)
t_vis=np.argmax(spread>np.radians(2))/FPS
# 다른 dt와 1번 진자 비교: 이웃 진자 간격(10^-6°)보다 작게 일치하는 마지막 시각
dev=np.abs(A[:,0,0]-B[:,0,0]); t_agree=np.argmax(dev>np.radians(1e-8))/FPS
tB=np.argmax((B[:,:,0].max(1)-B[:,:,0].min(1))>np.radians(2))/FPS
print(f"half-dt run: spread>2° at t={tB:.2f}s")
print(f"max rel energy drift {dE:.2e}; spread>2° at t={t_vis:.2f}s; dt-halving agrees below 1e-8° until t={t_agree:.2f}s")
print("spread deg at 5,8,10,12,15 s:",[round(float(np.degrees(spread[int(s*FPS)])),4) for s in (5,8,10,12,15)])
json.dump(dict(fps=FPS,n=N,frames=A.shape[0],angles=base64.b64encode(A.astype('<f4').tobytes()).decode(),t_vis=float(t_vis),spread=[float(x) for x in np.degrees(spread)]),open('data.json','w'))
