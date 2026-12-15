import json, numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=52.0)
D=json.load(open('data.json'))
addT=lambda n: 3.0+6.0*(n-1)/22 if n<=23 else 10.6+2.8*(n-24)/46
seen=set()
for i,d in enumerate(D['people']):
    t=addT(i+1); match=d in seen; seen.add(d)
    m.add_fast(m.tone(880 if match else 440+i*6,0.15 if not match else 0.6,0.5 if not match else 1.4),t,gain=0.1 if not match else 0.35,pan=np.cos(d/365*6.28)*0.5)
for t,f in [(0,392),(9.0,523),(9.1,659),(12.6,784),(15.6,587),(22.4,523),(22.7,784)]: m.add_fast(m.tone(f,0.7,1.8),t,gain=0.3)
for i in range(0,1000,25):
    tt=18.2+3.0*(i/1000)
    m.add_fast(m.noise_hit(0.03,0.006,0.5),tt,gain=0.08)
m.write('audio.wav')
