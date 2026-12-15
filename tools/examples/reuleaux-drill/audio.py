"""루로 드릴 효과음(numpy). 24초 루프: 끝에서 넘친 소리는 앞으로 감김."""
import numpy as np, wave
SR=48000;T=24.0;N=int(SR*T);t=np.arange(N)/SR
rng=np.random.default_rng(9);out=np.zeros(N)
def add(sig,t0):
    i=int(round(t0*SR));idx=(np.arange(len(sig))+i)%N;np.add.at(out,idx,sig)
def lp(x,a):
    y=np.empty_like(x);acc=0.0
    for i in range(len(x)): acc+=a*(x[i]-acc);y[i]=acc
    return y
def ting(f,g=0.22,d=2.0):
    n=int(d*SR);x=np.arange(n)/SR
    return g*sum(a*np.sin(2*np.pi*f*m*x)*np.exp(-x*k) for m,a,k in [(1,1,3),(2.76,.5,4.5),(5.4,.3,7)])*np.minimum(1,x*2000)
def boom(g):
    n=int(2.2*SR);x=np.arange(n)/SR;return g*np.sin(2*np.pi*46*x*(1+1.4*np.exp(-x*12)))*np.exp(-x*2.3)
def whoosh(d,g):
    n=int(d*SR);x=rng.standard_normal(n);u=np.linspace(0,1,n);a=0.02+0.22*np.sin(np.pi*u)**2
    y=np.zeros(n);p=q=0.0
    for i in range(n): p+=a[i]*(x[i]-p);q+=0.6*a[i]*(p-q);y[i]=p-q
    y*=np.sin(np.pi*u)**1.5;return g*y/(np.abs(y).max()+1e-9)
def chime(g):
    n=int(2.5*SR);x=np.arange(n)/SR
    return g*sum(np.sin(2*np.pi*f*x)*np.exp(-x*k)/j for j,(f,k) in enumerate([(523.25,2),(659.25,2.3),(783.99,2.6),(1046.5,3)],1))*np.minimum(1,x*200)
pf=lambda f:round(f*T)/T
# 드론
out+=0.08*np.sin(2*np.pi*pf(55)*t)+0.045*np.sin(2*np.pi*pf(82.4)*t)+0.02*np.sin(2*np.pi*pf(110)*t)
# 절삭음: scene의 drillOn과 같은 포락선 (0~4.4 켜짐, 4.4~4.9 꺼짐, 21.4~22.2 켜짐)
cl=lambda x:np.clip(x,0,1)
env=1-cl((t-4.4)/0.5)+cl((t-21.4)/0.8)
# 회전 3.4 rad/s, 꼭짓점 3개 → 벽 긁힘 주기 3*3.4/2π*... 접점 4개 x 3날
rot=3.4/(2*np.pi)
buzz=np.sin(2*np.pi*pf(118)*t)*0.5+np.sin(2*np.pi*pf(236)*t)*0.25+np.sin(2*np.pi*pf(354)*t)*0.12
scr=lp(rng.standard_normal(N),0.35)*(0.6+0.4*np.sin(2*np.pi*pf(12*rot)*t)**2)
out+=env*(0.16*buzz+0.32*scr)
add(whoosh(1.4,0.35),4.5);add(boom(0.9),6.0);add(chime(0.32),6.05)
add(ting(1900,0.2),8.6)
for k in range(4): add(ting(2100+180*k,0.16),11.6+0.12*k)
add(ting(1500,0.18),13.0);add(whoosh(1.2,0.3),15.2);add(ting(1300,0.2),16.6)
add(whoosh(1.0,0.3),18.0);add(boom(0.8),18.9);add(chime(0.3),18.95);add(whoosh(1.2,0.25),21.0)
out=np.tanh(out*1.1)*0.9
st=np.stack([out,np.roll(out,int(0.011*SR))*0.95],1)
w=wave.open('audio.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes());w.close();print('ok')
