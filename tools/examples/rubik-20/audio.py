import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
def turn(t,g=.5): m.add_fast(m.noise_hit(.16,.05,.25),t,gain=g); m.add_fast(m.noise_hit(.05,.01,.6),t+.24*(g>.4)+.1,gain=g*1.2)
for i in range(20): turn(.35+i*.37); N(.35+i*.37+.3,196*2**(i/12),.12,.4)
for f in (392,494,587,784): N(7.75,f,.3,1.6)
N(9.9,110,.5); turn(10.2,.7); N(10.9,139,.4)
for i in range(18): turn(11.1+i*.142,.35)
N(13.75,98,.4); turn(14.2,.7)
for f in (392,494,587,784,988): N(14.7,f,.3,1.8)
m.write('audio.wav')
