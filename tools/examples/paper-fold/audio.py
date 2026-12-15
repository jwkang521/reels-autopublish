import numpy as np, wave, json
SR=48000;T=24.0;N=int(SR*T);OFF=0.35
out=np.zeros(N); rng=np.random.default_rng(5)
F=json.load(open('times.json'))
def at(u): return (u-OFF)%T
def add(sig,t):
    i=int(t*SR); idx=(np.arange(len(sig))+i)%N; np.add.at(out,idx,sig)
def lp(x,a):
    y=np.empty_like(x);acc=0.0
    for i in range(len(x)): acc+=a*(x[i]-acc); y[i]=acc
    return y
def paper(d,gain):  # crisp rustle: high-passed noise with crackle
    n=int(d*SR);t=np.arange(n)/SR;x=rng.standard_normal(n)
    hp=np.diff(x,prepend=0)*0.5
    crack=(rng.random(n)<0.004)*rng.standard_normal(n)*3
    e=np.sin(np.pi*np.minimum(1,t/d))**0.7
    return gain*(hp+crack)*e
def thock(gain,f):
    n=int(0.4*SR);t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t*(1+0.8*np.exp(-t*35)))*np.exp(-t*12)
    c=rng.standard_normal(n)*np.exp(-t*180)*0.4
    return gain*(s+c)
def boom(gain,d=2.5,f=42):
    n=int(d*SR);t=np.arange(n)/SR
    return gain*np.sin(2*np.pi*f*t*(1+1.6*np.exp(-t*10)))*np.exp(-t*1.8)
def riser(d,gain):
    n=int(d*SR);t=np.arange(n)/SR;f=120+1100*(t/d)**2.2
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*0.45+lp(rng.standard_normal(n),0.25)*0.7
    return gain*s*(t/d)**2.5
def shimmer(d,gain):
    n=int(d*SR);t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in ((1046.5,1.2),(1567.98,1.5),(2093,1.9),(2637,2.4)))
    return gain*s*np.minimum(1,t*200)/2.5
def chime(gain):
    n=int(2.4*SR);t=np.arange(n)/SR
    return gain*sum(np.sin(2*np.pi*f*t)*np.exp(-t*k)/j for j,(f,k) in enumerate([(392,2),(523.25,2.3),(783.99,2.6)],1))*np.minimum(1,t*200)
def whoosh(d,gain,rev=False):
    n=int(d*SR);x=rng.standard_normal(n);tt=np.linspace(0,1,n)
    a=0.02+0.3*(tt**2 if not rev else tt**3)
    y=np.empty(n);acc=0;acc2=0
    for i in range(n): acc+=a[i]*(x[i]-acc);acc2+=0.5*a[i]*(acc-acc2);y[i]=acc-acc2
    y*=(tt**2 if rev else np.sin(np.pi*tt))
    return gain*y/(np.abs(y).max()+1e-9)
t=np.arange(N)/SR
pf=lambda f: round(f*T)/T
out+=0.07*np.sin(2*np.pi*pf(55)*t)+0.045*np.sin(2*np.pi*pf(82.5)*t)+0.02*np.sin(2*np.pi*pf(164.8)*t)
MIL={15,23,27,32}
for f in F:
    n,s,d=f['n'],f['s'],f['d']; land=s+d
    if n<=14: add(paper(min(d,0.45),0.10*(1-n/20)),at(s))
    elif n<42: add(whoosh(max(d,0.18),0.10),at(s))
    if n<42:
        add(thock(0.28+0.012*n,140-2.4*n),at(land))
        if n in MIL: add(boom(0.45,1.8,46),at(land)); add(shimmer(1.2,0.10),at(land))
L42=F[-1]['s']+F[-1]['d']
add(riser(L42-12.6,0.30),at(12.6))
add(whoosh(F[-1]['d'],0.25),at(F[-1]['s']))
add(boom(0.95,3.0,38),at(L42)); add(shimmer(2.5,0.28),at(L42)); add(thock(0.6,60),at(L42))
add(chime(0.40),at(18.15))
add(shimmer(1.0,0.12),at(21.25))
add(whoosh(1.4,0.40,rev=True),at(22.55))
add(paper(0.3,0.08),at(23.9))
out=np.tanh(out*1.15)*0.9
st=np.stack([out,np.roll(out,int(0.011*SR))*0.95],1)
w=wave.open('sfx.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
w.writeframes((st*32767).astype(np.int16).tobytes());w.close();print('ok',np.abs(out).max())
