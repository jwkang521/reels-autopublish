import numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=24.0; m=Mix(T)
m.drone(base=55.0)
def ph(u,a,b): return min(1,max(0,(u-a)/(b-a)))
def eio(t): t=min(1,max(0,t)); return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
def z(u): p=ph(u,0,10.2); return 0.25+9.25*(0.65*p+0.35*eio(p))
ts=np.arange(0,10.6,1/1000); prev=int(np.floor(z(0)+0.35))
for t in ts:
    n=int(np.floor(z(t)+0.35))
    if n!=prev and 1<=n<=12:
        m.add_fast(m.tone(660*2**((n-1)/12*2),0.25,0.8),t,gain=0.28,pan=0.3); prev=n
for t,f in [(10.9,220),(11.8,330),(13.7,392),(15.0,440),(16.0,494),(17.4,587),(20.3,523),(20.8,784)]:
    m.add_fast(m.tone(f,0.6,1.6),t,gain=0.35)
m.add_fast(m.noise_hit(0.5,0.15,0.05),17.4,gain=0.5)
m.write('audio.wav')
