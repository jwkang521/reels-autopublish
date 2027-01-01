import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
C=[(0,3),(1.2,22),(3.2,130),(6.6,9000)]; lt=[c[0] for c in C]; ln=[math.log(c[1]) for c in C]; nx=0
for i in range(3,9000):
    u=float(np.interp(math.log(i),ln,lt))
    if u<nx: continue
    nx=u+.028; N(u,523*2**(D['wave'][i][0]/2.2),.13 if u<3 else .07,.06,D['wave'][i][0]/2.4)
chord(5.2,(262,330,392,523)); 
for i in range(12): N(7.1+i*.2,330*(1+.25*(i%3)),.1,.4,(-1)**i*.5)
chord(10,(110,165),.25); N(10.3,880,.2,.15); N(10.45,880,.2,.15); chord(12.3,(98,147,185),.25); chord(13.9,(262,330,392,523,659))
m.write('audio.wav')
