import numpy as np, json, wave
d=json.load(open('data.json')); I=d['info']; T=I['T']
SR=48000
# same time remap as scene.html (video t -> physics tau)
S=[12.2,13.0,17.4,18.2]; SLO=0.25
def ease(x):
    x=min(max(x,0),1); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def rate(t):
    if t<S[0] or t>S[3]: return 1.0
    if t<S[1]: return 1+(SLO-1)*ease((t-S[0])/(S[1]-S[0]))
    if t<S[2]: return SLO
    return SLO+(1-SLO)*ease((t-S[2])/(S[3]-S[2]))
dt=1/600.; ts=np.arange(0,40,dt); r=np.array([rate(t) for t in ts]); tau=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2*dt)])
TV=float(np.interp(T,tau,ts)); DUR=TV; N=int(SR*DUR); print('TV',TV)
t2v=lambda tt: float(np.interp(tt,tau,ts))
rng=np.random.default_rng(5); out=np.zeros((N,2)); t=np.arange(N)/SR
def add(sig,t0,g=1.0,pan=0.0):
    i=int(round(t0*SR))
    for sh in (0,-N,N):     # wrap for seamless loop
        j=i+sh; a=max(j,0); b=min(j+len(sig),N)
        if b>a:
            l=np.sqrt((1-pan)/2); rr=np.sqrt((1+pan)/2)
            out[a:b,0]+=sig[a-j:b-j]*g*l; out[a:b,1]+=sig[a-j:b-j]*g*rr
def lp(x,a):
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def env(n,dec,att=0.002):
    x=np.arange(n)/SR; return np.minimum(1,x/att)*np.exp(-x/dec)
# drone bed (periodic over DUR)
for f,g in [(41.2,0.08),(61.7,0.05),(82.4,0.035),(123.5,0.015)]:
    k=round(f*DUR)/DUR
    out[:,0]+=g*np.sin(2*np.pi*k*t); out[:,1]+=g*np.sin(2*np.pi*k*t+0.7)
# clunks: heavy thud + metal rattle + glass clink + splash
def clunk(h=1.0):
    n=int(0.5*SR); x=np.arange(n)/SR
    thud=np.sin(2*np.pi*(55+90*np.exp(-x/0.02))*x)*np.exp(-x/0.09)
    rat=lp(rng.standard_normal(n),0.25)*np.exp(-x/0.035)*0.5
    clink=sum(np.sin(2*np.pi*f*x)*np.exp(-x/0.12)/(j+1) for j,f in enumerate([2630*h,3910*h,5210*h]))*0.12
    spl=lp(rng.standard_normal(n),0.5)*np.exp(-np.maximum(x-0.03,0)/0.08)*(x>0.02)*0.12
    return thud+rat+clink+spl
for e in d['events']:
    tv=t2v(e['t']); add(clunk(1.0+0.03*rng.standard_normal()),tv,0.9 if e['w']==0 else 0.7,0.25 if e['w']==0 else -0.25)
# rolling whir on humps (physics: car on humps when front axle hump flag)
fr=np.array(d['frames']); fps=I['FPS']
tt=t.copy(); taus=np.interp(tt,ts,tau)
on=np.interp(taus,np.arange(len(fr))/fps,(fr[:,3]+fr[:,7])/2)
on=lp(on,0.0005)
rs=np.interp(tt,ts,r)
whir=lp(rng.standard_normal(N),0.02)*3*on*(0.35+0.65*rs)
hum=np.sin(2*np.pi*np.cumsum(95+20*rs)/SR)*on*0.06
out[:,0]+=whir*0.08+hum; out[:,1]+=whir*0.08+hum
# motor putter everywhere (steady, quieter in slow-mo)
put=np.sign(np.sin(2*np.pi*np.cumsum(18*rs)/SR))*lp(rng.standard_normal(N),0.05)*0.02
out[:,0]+=put; out[:,1]+=put
def whoosh(dur):
    n=int(dur*SR); x=np.linspace(0,1,n); return lp(rng.standard_normal(n),0.1)*np.sin(np.pi*x)**2*2
def chime(fs,dec=1.6,dur=2.5):
    n=int(dur*SR); x=np.arange(n)/SR; s=np.zeros(n)
    for j,f in enumerate(fs): s+=np.sin(2*np.pi*f*x)*np.exp(-x/dec)/(1+j*0.4)+0.25*np.sin(2*np.pi*f*2.01*x)*np.exp(-x/(dec*0.4))
    return s*np.minimum(1,x/0.004)
def boom(dur=1.4):
    n=int(dur*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*(38+45*np.exp(-x/0.1))*x)*np.exp(-x/0.5)
add(whoosh(1.0),4.3,0.35)                 # approaching the humps
add(chime([523.3,784.0],1.2,2),5.0,0.08)
add(whoosh(1.4),11.6,0.55); add(boom(),12.6,0.8)   # slow-mo drop
for k in range(7): add(chime([2100+300*k],0.15,0.4),13.4+k*0.09,0.05,(k-3)/4)   # chain jingle
add(whoosh(1.5),15.3,0.5)                 # flip
add(boom(),16.8,0.9); add(chime([523.3,659.3,784,1046.5],2.0,3.5),16.8,0.28)
add(chime([1046.5],0.3,0.6),18.6,0.12)
add(whoosh(1.0),21.6,0.35)
out=np.tanh(out*1.2); out/=np.abs(out).max()/0.89
w=wave.open('out/audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print('ok', DUR)
