import numpy as np, json, wave
SR=48000; DUR=21.5; N=int(SR*DUR); rng=np.random.default_rng(3)
d=json.load(open('data.json')); SLOW=7; TGO=1.5; TT=15.0; TS=4
R=d['R']; ge=d['g']*d['K']
out=np.zeros((N,2))
t=np.arange(N)/SR
def env(n,a,dec): 
    x=np.arange(n)/SR; return np.minimum(1,x/max(a,1e-4))*np.exp(-x/dec)
def add(sig,t0,gain=1.0,pan=0.0):
    i=int(t0*SR); n=min(len(sig),N-i)
    if n<=0: return
    l=np.sqrt((1-pan)/2); r=np.sqrt((1+pan)/2)
    out[i:i+n,0]+=sig[:n]*gain*l; out[i:i+n,1]+=sig[:n]*gain*r
def lp(x,a):  # one-pole lowpass, a in (0,1)
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
# --- drone bed (loop-friendly: same at both ends)
for f,g in [(55,0.10),(82.4,0.06),(110,0.04),(164.8,0.02)]:
    out[:,0]+=g*np.sin(2*np.pi*f*t+0.3)*(0.8+0.2*np.sin(2*np.pi*t/DUR*2))
    out[:,1]+=g*np.sin(2*np.pi*f*1.003*t)*(0.8+0.2*np.sin(2*np.pi*t/DUR*2))
# --- ticks before the gate (tension)
def tick(f=2200):
    n=int(0.05*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*f*x)*np.exp(-x/0.008)
for k,tt in enumerate([0.0,0.5,1.0]): add(tick(),tt,0.35)
for tt in [20.5,21.0]: add(tick(),tt,0.35)
# --- gate clack
n=int(0.25*SR); x=np.arange(n)/SR
clack=(rng.standard_normal(n)*np.exp(-x/0.012)*0.8+np.sin(2*np.pi*180*x)*np.exp(-x/0.06))
add(clack,TGO,0.9)
# --- rolling rumble per ball, amplitude ~ speed
pans={'line':-0.4,'dive':0.4,'cycloid':0.0}
for k,p in d['paths'].items():
    T=p['T']; tt=np.array(p['t']); y=np.array(p['pts'])[:,1]
    i0=int(TGO*SR); i1=int((TGO+SLOW*T)*SR)
    tr=(np.arange(i0,i1)/SR-TGO)/SLOW
    yy=np.interp(tr,tt,y); v=np.sqrt(2*ge*np.maximum(yy,0)); vn=v/3.0
    noise=lp(rng.standard_normal(i1-i0),0.04)*6
    hum=np.sin(2*np.pi*np.cumsum(60+90*vn)/SR)
    sig=(noise*0.6+hum*0.4)*vn*0.35
    add(sig,TGO,1.0,pans[k])
    # finish impact
    n=int(0.8*SR); x=np.arange(n)/SR
    thump=np.sin(2*np.pi*(70+60*np.exp(-x/0.05))*x)*np.exp(-x/0.18)
    add(thump,TGO+SLOW*T,0.9 if k=='cycloid' else 0.5,pans[k])
# --- winner chime
def chime(freqs,dec=1.6,dur=2.5):
    n=int(dur*SR); x=np.arange(n)/SR; s=np.zeros(n)
    for j,f in enumerate(freqs): s+=np.sin(2*np.pi*f*x)*np.exp(-x/dec)/(1+j*0.4)+0.3*np.sin(2*np.pi*f*2.01*x)*np.exp(-x/(dec*0.4))
    return s*np.minimum(1,x/0.005)
add(chime([659.3,987.8,1318.5]),TGO+SLOW*d['paths']['cycloid']['T'],0.22)
# --- whooshes
def whoosh(dur=0.9,rev=False):
    n=int(dur*SR); x=np.linspace(0,1,n)
    e=np.sin(np.pi*x)**2 if not rev else x**3
    s=lp(rng.standard_normal(n),0.12)*e
    return s*2.2
add(whoosh(0.7),7.35,0.5)          # headline
n=int(1.2*SR);x=np.arange(n)/SR
boom=np.sin(2*np.pi*(45+40*np.exp(-x/0.1))*x)*np.exp(-x/0.5); add(boom,7.6,0.9)
# reveal shimmer (rising arpeggio while circle rolls 9.8-12.4)
for j,f in enumerate([523.3,659.3,784,987.8,1174.7,1318.5]):
    add(chime([f],dec=0.9,dur=1.5),9.8+j*0.43,0.10)
add(whoosh(1.2),13.3,0.6)
add(tick(1500),TT,0.5); add(clack,TT,0.5)
# tautochrone rolling (three balls, same SHM)
meet=TT+TS*np.pi*np.sqrt(R/ge)
i0=int(TT*SR); i1=int(19.4*SR); tr=(np.arange(i0,i1)/SR-TT)/TS; w=np.sqrt(ge/(4*R))
for th0,pan in [(0.55,0.4),(1.35,0),(2.15,-0.4)]:
    s0=4*R*np.cos(th0/2); v=np.abs(s0*w*np.sin(w*tr)); vn=v/2.0
    sig=lp(rng.standard_normal(i1-i0),0.04)*6*vn*0.3*np.minimum(1,(19.4-np.arange(i0,i1)/SR)/0.5)
    add(sig,TT,1.0,pan)
add(chime([523.3,659.3,784,1046.5],dec=2.0,dur=3.5),meet,0.30)
nb=int(1.5*SR);x=np.arange(nb)/SR; add(np.sin(2*np.pi*(40+50*np.exp(-x/0.08))*x)*np.exp(-x/0.6),meet,1.0)
add(whoosh(1.1),19.3,0.5)
# --- master
out=np.tanh(out*1.1)
fade=int(0.02*SR); out[:fade]*=np.linspace(0,1,fade)[:,None]; out[-fade:]*=np.linspace(1,0,fade)[:,None]
out/=np.abs(out).max()/0.89
w=wave.open('../out/audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
print('events: win',TGO+SLOW*d['paths']['cycloid']['T'],'meet',meet)
