import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
def whoosh(t,g=.5):
    n=int(.5*m.sr); x=np.linspace(-1,1,n); m.add_fast(np.convolve(m.rng.standard_normal(n),np.ones(24)/24,'same')*np.exp(-(x*2.6)**2)*3,max(0,t-.25),gain=g)
def spin(a,b,r,g=.07,f=196):
    for k in range(int((b-a)*r*2)): N(a+k/(2*r),f*(1.5 if k%2 else 1),g,.09,.5 if k%2 else -.5)
fl=D['flips']; spin(0,6.1,1.79); spin(13.6,16.9,1.79); spin(6.2,9.9,1.76,.05,262); spin(10,13.5,1.6,.07,220)
for f in fl:
    for u in ((f-.1)/1.12,(f-9.3)/1.12+13.5):
        if (0<u<6.1) or (13.6<u<16.9): whoosh(u,.8); N(u,523,.2,.5); N(u+.05,784,.14,.5)
chord(3.4,(196,294,392)); N(8.2,523,.3,.8); chord(10,(131,196,262,392),.22); chord(13.6,(262,330,392,523))
m.write('audio.wav')
