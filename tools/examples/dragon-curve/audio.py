"""Sound design (numpy only). Paper rustle on each fold, a soft press on collapse, a rising pluck on each unfold stage,
low boom + shimmer on the reveal, reverse whoosh on the rewind. Silent viewing works: all info is on screen."""
import json, sys, numpy as np, wave
sys.path.insert(0, '/mnt/project-files/reels-toolkit/production')
from audio_lib import Mix
E = json.load(open('events.json')); T = E['T_END']; SR = 48000
m = Mix(T, seed=9); rng = m.rng
def paper(d, g):
    n=int(d*SR); t=np.arange(n)/SR; x=rng.standard_normal(n); hp=np.diff(x,prepend=0)*0.5
    crack=(rng.random(n)<0.004)*rng.standard_normal(n)*3; e=np.sin(np.pi*np.minimum(1,t/d))**0.7
    return g*(hp+crack)*e
def thock(f, dec=0.08):
    n=int(0.4*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*f*t*(1+0.8*np.exp(-t*35)))*np.exp(-t/dec)+rng.standard_normal(n)*np.exp(-t*180)*0.3
def boom(d=2.6, f=40):
    n=int(d*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t*(1+1.6*np.exp(-t*10)))*np.exp(-t*1.7)
def shimmer(d):
    n=int(d*SR); t=np.arange(n)/SR
    return sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in ((523.25,0.9),(783.99,1.1),(1046.5,1.4),(1567.98,1.8),(2093,2.3)))*np.minimum(1,t*200)/3
def whoosh(d, rev=False):
    n=int(d*SR); x=rng.standard_normal(n); tt=np.linspace(0,1,n); a=0.02+0.3*(tt**3 if rev else tt**2)
    y=np.empty(n); acc=acc2=0.0
    for i in range(n): acc+=a[i]*(x[i]-acc); acc2+=0.5*a[i]*(acc-acc2); y[i]=acc-acc2
    y*= tt**2 if rev else np.sin(np.pi*tt); return y/(np.abs(y).max()+1e-9)
m.drone(base=55.0, gains=(0.06,0.04,0.025,0.012))
for j,(s,d) in enumerate(E['FOLD']):
    m.add_fast(paper(d*0.9, 0.12), max(0,s+0.05)); m.add_fast(thock(150-12*j)*0.30, s+d)
m.add_fast(paper(0.6,0.07), 3.6); m.add_fast(thock(70,0.15)*0.35, 4.3)
# pentatonic rise for each unfold stage
scale=[0,2,4,7,9]; 
for k,(s,d) in enumerate(E['ST']):
    semi=scale[k%5]+12*(k//5); f=220*2**(semi/12)
    m.add_fast(m.tone(f,0.5,1.2)*0.22, s+d, pan=0.3*np.sin(k))
    m.add_fast(paper(min(d,0.4),0.04), s)
e12=E['ST'][11][0]+E['ST'][11][1]; m.add_fast(boom(1.8,46)*0.4, e12)
m.add_fast(boom()*0.8, E['REVEAL']); m.add_fast(shimmer(3.5)*0.35, E['REVEAL']); m.add_fast(shimmer(3.0)*0.15, E['REVEAL']+0.02, pan=0.5)
r0,r1=E['RW']; m.add_fast(whoosh(r1-r0+0.2, rev=True)*0.35, r0); m.add_fast(thock(120)*0.25, r1)
m.out=np.tanh(m.out*1.3)
m.write('audio.wav')
print('ok')
