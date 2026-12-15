import numpy as np, json, wave
SR=48000; DUR=24.0; N=int(SR*DUR); rng=np.random.default_rng(4)
d=json.load(open('data.json')); wt=np.array(d['warp_t']); ws=np.array(d['warp_s'])
def real(s): return np.where(s<0, s, np.interp(s,ws,wt))
def rate_at(t): return np.interp(t,wt[1:],np.diff(ws)/np.diff(wt))
T_CURVE,T_PATHS,T_DRAIN=15.35,17.7,20.55
out=np.zeros((N,2)); t=np.arange(N)/SR
def wrap(x): return np.where(x<0,x+DUR,x)
def conv_add(times,gains,kernel,pans):
    for ch in (0,1):
        imp=np.zeros(N); idx=(times*SR).astype(int); ok=(idx>=0)&(idx<N)
        pg=np.sqrt((1-pans)/2) if ch==0 else np.sqrt((1+pans)/2)
        np.add.at(imp,idx[ok],(gains*pg)[ok])
        L=1<<int(np.ceil(np.log2(N+len(kernel))))
        y=np.fft.irfft(np.fft.rfft(imp,L)*np.fft.rfft(kernel,L),L)[:N+len(kernel)]
        out[:,ch]+=y[:N]; out[:len(kernel)-1,ch]+=y[N:N+len(kernel)-1]  # wrap tail for loop
def add(sig,t0,gain=1.0,pan=0.0):
    i=int(t0*SR); n=min(len(sig),N-i)
    if n<=0: return
    out[i:i+n,0]+=sig[:n]*gain*np.sqrt((1-pan)/2); out[i:i+n,1]+=sig[:n]*gain*np.sqrt((1+pan)/2)
def tone(f,dec,dur,harm=((1,1),(2.76,0.35),(5.4,0.12))):
    n=int(dur*SR); x=np.arange(n)/SR; s=sum(a*np.sin(2*np.pi*f*h*x)*np.exp(-x/(dec/(1+h*0.6))) for h,a in harm)
    return s*np.minimum(1,x/0.002)
def lp(x,a):
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
# ---- drone bed (identical phase at both ends: integer cycles over DUR)
for f,g in [(55,0.07),(82.5,0.05),(110,0.03),(165,0.015)]:
    ff=round(f*DUR)/DUR; lfo=0.75+0.25*np.sin(2*np.pi*t/DUR*3)
    out[:,0]+=g*np.sin(2*np.pi*ff*t)*lfo; out[:,1]+=g*np.sin(2*np.pi*(ff+1/DUR)*t+0.4)*lfo
# ---- peg ticks (all balls), pitch drops with slow motion
hits=[];pans=[];gold=d['gold']
for i,b in enumerate(d['balls']):
    if i==gold: continue
    h=np.array(b['hits']); x=np.array([seg[3] for seg in b['s'][:12]])
    hits+=list(h); pans+=list((x-540)/600)
hits=np.array(hits); pans=np.clip(np.array(pans),-0.9,0.9)
rt=real(hits); keep=(rt>-5)&~((rt>T_DRAIN)&(hits>0)); rt=wrap(rt[keep]); pans=pans[keep]
r=rate_at(rt)
for lo,hi,fac in [(0,0.7,0.55),(0.7,2,1.0)]:
    m=(r>=lo)&(r<hi)
    for f in [2400,3100,3700,4400,5200]:
        mm=m&(rng.random(m.size)<0.2)
        k=tone(f*fac,0.012 if fac==1 else 0.03,0.08)
        conv_add(rt[mm],np.full(mm.sum(),0.035*(1.4 if fac<1 else 1)),k,pans[mm])
# ---- landings: soft marimba thunk, pitch by bin (pentatonic), damped
penta=[0,2,4,7,9,12,14,16,19,21,24,26,28]
for kk in range(13):
    lt=np.array([b['land'] for i,b in enumerate(d['balls']) if b['k']==kk and i!=gold])
    if not len(lt): continue
    lr=wrap(real(lt)); f=220*2**(penta[kk]/12)
    k=tone(f,0.09,0.35,((1,1),(4,0.25)))+0.3*tone(f*0.5,0.05,0.35,((1,1),))
    conv_add(lr,np.full(len(lr),0.05),k,np.full(len(lr),(kk-6)/8))
# ---- gold ball: melodic random walk, right=up left=down
gb=d['balls'][gold]; step=7
for j,h in enumerate(gb['hits']):
    step+=1 if gb['d'][j] else -1
    add(tone(392*2**(penta[step]/12)/2,0.6,1.6),float(real(np.array(h))),0.22,(gb['s'][j][3]-540)/700)
add(tone(196,1.0,2.5,((1,1),(2,0.5),(3,0.2))),float(real(np.array(gb['land']))),0.35)
# ---- whooshes for slow-mo in/out
def whoosh(dur,down=True):
    n=int(dur*SR); x=np.linspace(0,1,n); e=np.sin(np.pi*x)**2
    return lp(rng.standard_normal(n),0.10)*e*2.0
add(whoosh(0.9),2.2,0.55); n=int(1.0*SR); x=np.arange(n)/SR
add(np.sin(2*np.pi*np.cumsum(180*np.exp(-x/0.3)+40)/SR)*np.exp(-x/0.5),2.55,0.35)
add(whoosh(0.8),7.45,0.45)
# ---- hook ping
add(tone(1318.5,0.4,1.0),0.25,0.10); add(tone(1760,0.4,1.0),0.55,0.06)
# ---- reveal: boom + rising arpeggio while curve draws
n=int(1.8*SR);x=np.arange(n)/SR
add(np.sin(2*np.pi*(38+50*np.exp(-x/0.1))*x)*np.exp(-x/0.7),T_CURVE,1.0)
for j,f in enumerate([261.6,329.6,392,523.3,659.3,784,1046.5]):
    add(tone(f,1.2,2.5),T_CURVE+j*0.17,0.11,(j-3)/4)
add(tone(523.3,2.0,3.5)+tone(659.3,2.0,3.5)+tone(784,2.0,3.5),T_CURVE+1.25,0.12)
# paths: soft chime + bell for 924
add(tone(1046.5,1.4,2.5)+0.6*tone(1568,1.0,2.5),T_PATHS,0.12)
add(tone(784,1.6,2.5),T_PATHS+0.75,0.12)
# ---- drain: trapdoor clack + cascade
n=int(0.3*SR); x=np.arange(n)/SR
clack=rng.standard_normal(n)*np.exp(-x/0.015)*0.7+np.sin(2*np.pi*160*x)*np.exp(-x/0.08)
add(clack,T_DRAIN,0.8)
n=int(1.4*SR); x=np.arange(n)/SR
casc=lp(rng.standard_normal(n),0.25)*np.minimum(1,x/0.05)*np.exp(-x/0.4)*3
add(casc,T_DRAIN+0.05,0.5)
# ---- master
out=np.tanh(out*1.2)
out/=np.abs(out).max()/0.89
w=wave.open('out/audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print('ok')
