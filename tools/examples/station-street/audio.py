import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=43.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
TICK=lambda t: m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
import numpy as np
def whoosh(t,d,g):                                   # 지나가는 바람 소리(길이=실제 통과 시간 기준)
    s=m.noise_hit(d,d*10,.12); s=s*np.sin(np.linspace(0,np.pi,len(s)))**2; m.add_fast(s,t,gain=g)
whoosh(1.55,.25,2.2); whoosh(4.8,3.6,.5); whoosh(9.3,.7,1.8); whoosh(11.2,.3,1.8); whoosh(12.95,.25,2.4); whoosh(14.1,3,.9)
for t in (3.25,3.75,4.25): TICK(t)
for t,f in [(1.6,98),(8.2,262),(9.9,330),(11.5,392),(13,98),(13.2,523),(17.2,294),(18,196),(21.3,392),(22.2,587)]: N(t,f)
m.write('audio.wav')
