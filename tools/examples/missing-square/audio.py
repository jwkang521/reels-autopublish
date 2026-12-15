import numpy as np, wave
SR=48000;T=24.0;N=int(SR*T);U0=0.5
out=np.zeros(N)
rng=np.random.default_rng(3)
def at(u): return ((u-U0)%T)
def add(sig,t):
    i=int(t*SR); n=len(sig)
    idx=(np.arange(n)+i)%N; np.add.at(out,idx,sig)
def env(n,a,r):
    e=np.ones(n);ai=int(a*SR);ri=int(r*SR)
    e[:ai]=np.linspace(0,1,ai);e[-ri:]*=np.linspace(1,0,ri)**2;return e
def lp(x,alpha):
    y=np.zeros_like(x);acc=0
    for i in range(len(x)):
        acc+=alpha*(x[i]-acc);y[i]=acc
    return y
def whoosh(d,gain=0.35):
    n=int(d*SR);x=rng.standard_normal(n)
    # sweeping bandpass via two lowpass diffs with time-varying cutoff
    t=np.linspace(0,1,n);a=0.02+0.25*np.sin(np.pi*t)**2
    y=np.zeros(n);acc=0;acc2=0
    for i in range(n):
        acc+=a[i]*(x[i]-acc);acc2+=0.6*a[i]*(acc-acc2);y[i]=acc-acc2
    y*=np.sin(np.pi*t)**1.5
    return gain*y/ (np.abs(y).max()+1e-9)
def thock(gain=0.6,f=95):
    n=int(0.35*SR);t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t*(1+0.6*np.exp(-t*40)))*np.exp(-t*14)
    c=rng.standard_normal(n)*np.exp(-t*160)*0.5
    return gain*(s+c)
def boom(gain=0.9):
    n=int(2.2*SR);t=np.arange(n)/SR
    s=np.sin(2*np.pi*48*t*(1+1.5*np.exp(-t*12)))*np.exp(-t*2.2)
    sh=sum(np.sin(2*np.pi*f*t)*np.exp(-t*3) for f in (1318,1975,2637))*0.06
    return gain*(s+sh)
def riser(d,gain=0.4):
    n=int(d*SR);t=np.arange(n)/SR;f=200+900*(t/d)**2
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*0.5+lp(rng.standard_normal(n),0.3)*0.6
    return gain*s*(t/d)**2
def zap(d=1.0,gain=0.35):
    n=int(d*SR);t=np.arange(n)/SR;f=2400-1800*t/d
    return gain*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2)*np.minimum(1,t*80)
def ping(f=1760,gain=0.25,d=1.2):
    n=int(d*SR);t=np.arange(n)/SR
    return gain*(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t))*np.exp(-t*4)*np.minimum(1,t*300)
def chime(gain=0.45):
    n=int(2.5*SR);t=np.arange(n)/SR
    return gain*sum(np.sin(2*np.pi*f*t)*np.exp(-t*k)/j for j,(f,k) in enumerate([(523.25,2),(659.25,2.3),(783.99,2.6),(1046.5,3)],1))*np.minimum(1,t*200)
def shimmer(d,gain=0.18):
    n=int(d*SR);t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*(f*(1+0.5*t/d))*t) for f in (880,1320,1760))
    return gain*s*np.sin(np.pi*t/d)/3
# drone: periodic over T (frequencies k/T)
t=np.arange(N)/SR
def pf(f): return round(f*T)/T
dr=0.10*np.sin(2*np.pi*pf(55)*t)+0.06*np.sin(2*np.pi*pf(82.5)*t)+0.03*np.sin(2*np.pi*pf(110.3)*t)
dr*=0.7+0.3*np.sin(2*np.pi*t/T*4)
out+=dr
# heartbeat-ish pulse under the "prediction" pause
# piece moves
for i in range(4):
    a=i*0.16; add(whoosh(1.25,0.30),at(a)); add(thock(0.55,90+i*12),at(a+1.25))
for i in range(4):
    add(whoosh(1.3,0.22),at(4.0+[0,0.08,0.22,0.3][i]))
    add(thock(0.75,80+i*10),at(5.35+[0,0.14,0.28,0.42][i]+0.22))
for i in range(4): add(ping(1200+i*150,0.06,0.3),at(3.6+i*0.1))  # lift ticks
add(boom(0.8),at(6.0))
add(ping(2093,0.12,1.5),at(7.0))
add(riser(1.7,0.35),at(10.6))
add(zap(1.2,0.3),at(12.3))
add(boom(0.5),at(12.3))
add(ping(1568,0.2),at(14.6)); add(ping(1480,0.2),at(15.3))
add(shimmer(1.8),at(17.4))
add(chime(0.5),at(19.2)); add(boom(0.5),at(19.2))
add(whoosh(1.6,0.35),at(21.6))
# soft limiter
out=np.tanh(out*1.1)*0.9
st=np.stack([out,np.roll(out,int(0.012*SR))*0.95],1)
w=wave.open('sfx.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
w.writeframes((st*32767).astype(np.int16).tobytes());w.close()
print('ok')
