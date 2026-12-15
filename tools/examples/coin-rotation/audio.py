import numpy as np, wave, json
SR=48000;T=23.0;N=int(SR*T)
S=json.load(open('state.json'))
rng=np.random.default_rng(5);out=np.zeros(N)
def add(sig,t):
    i=int(round(t*SR));idx=(np.arange(len(sig))+i)%N;np.add.at(out,idx,sig)
def lp(x,a):
    y=np.empty_like(x);acc=0.0
    for i in range(len(x)): acc+=a*(x[i]-acc);y[i]=acc
    return y
def ting(f=2200,g=0.25,d=2.0):
    n=int(d*SR);t=np.arange(n)/SR
    parts=[(1,1,3.0),(2.76,0.5,4.5),(5.40,0.3,7),(8.93,0.15,10)]
    s=sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in parts)
    return g*s*np.minimum(1,t*2000)
def boom(g=0.8):
    n=int(2.2*SR);t=np.arange(n)/SR
    return g*np.sin(2*np.pi*46*t*(1+1.4*np.exp(-t*12)))*np.exp(-t*2.3)
def whoosh(d,g=0.3):
    n=int(d*SR);x=rng.standard_normal(n);t=np.linspace(0,1,n);a=0.02+0.22*np.sin(np.pi*t)**2
    y=np.zeros(n);acc=0;acc2=0
    for i in range(n): acc+=a[i]*(x[i]-acc);acc2+=0.6*a[i]*(acc-acc2);y[i]=acc-acc2
    y*=np.sin(np.pi*t)**1.5;return g*y/(np.abs(y).max()+1e-9)
def riser(d,g=0.3):
    n=int(d*SR);t=np.arange(n)/SR;f=180+700*(t/d)**2
    return g*(np.sin(2*np.pi*np.cumsum(f)/SR)*0.5+lp(rng.standard_normal(n),0.25)*0.6)*(t/d)**2
def chime(g=0.35):
    n=int(2.5*SR);t=np.arange(n)/SR
    return g*sum(np.sin(2*np.pi*f*t)*np.exp(-t*k)/j for j,(f,k) in enumerate([(523.25,2),(659.25,2.3),(783.99,2.6),(1046.5,3)],1))*np.minimum(1,t*200)
t=np.arange(N)/SR
pf=lambda f:round(f*T)/T
out+=0.09*np.sin(2*np.pi*pf(55)*t)+0.05*np.sin(2*np.pi*pf(82.4)*t)+0.025*np.sin(2*np.pi*pf(110)*t)
out*=0.75+0.25*np.sin(2*np.pi*t/T*3)**2
# rolling rumble ~ speed of the coin centre (exact from state)
cx=np.array([s['cx'] for s in S]);cy=np.array([s['cy'] for s in S]);fs=np.arange(len(S))/30
v=np.hypot(np.diff(cx,append=cx[0]),np.diff(cy,append=cy[0]))*30
v[np.array([s['seg'] in('unroll','curl','grow','shrink') for s in S])]=0
v=np.minimum(v,6)/6
env=np.interp(t,fs,v,period=T)
noise=lp(rng.standard_normal(N),0.08)-lp(rng.standard_normal(N),0.01)*0.5
out+=0.55*env*noise*(1+0.3*np.sin(2*np.pi*pf(13)*t))
for tt,n in [(3.8,1),(8.0,2),(13.0,1),(14.8,2),(18.733,1),(19.167,2),(19.633,3),(20.3,4)]:
    add(ting(1900+250*n,0.22),tt)
add(riser(1.6,0.25),2.2);add(boom(0.6),3.8)
add(boom(0.9),8.0);add(chime(0.35),8.05)
add(whoosh(1.2,0.3),9.4);add(whoosh(1.4,0.3),13.4);add(boom(0.5),14.8)
add(chime(0.3),15.4);add(whoosh(0.8,0.3),17.4);add(boom(0.8),20.3);add(chime(0.3),20.35);add(whoosh(0.9,0.3),20.9)
out=np.tanh(out*1.1)*0.9
st=np.stack([out,np.roll(out,int(0.011*SR))*0.95],1)
w=wave.open('sfx.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes());w.close();print('ok')
