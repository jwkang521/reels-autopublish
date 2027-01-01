import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
S=[(0,0),(3.3,1),(5.7,3),(7.9,4),(13.55,2),(15.1,1),(16.45,None)]
for (a,k),(b,_) in zip(S,S[1:]):
    n=int((b-a)*m.sr); x=np.arange(n)/m.sr; f=D[k]['f']; e=np.minimum(1,x/.04)*np.minimum(1,(b-a-x)/.06)
    y=(np.sin(2*np.pi*f*x)+.25*np.sin(4*np.pi*f*x))*e*(.85+.15*np.sin(2*np.pi*5*x)); m.add_fast(y,a,gain=.16*(500/f)**.35)
    h=np.convolve(m.rng.standard_normal(n),np.ones(4)/4,'same')*np.exp(-x/.5); m.add_fast(h,a,gain=.22)
n=int(.55*m.sr); m.add_fast(m.rng.standard_normal(n)*np.hanning(n),16.44,gain=.25); boom(10,.8)
m.write('audio.wav')
