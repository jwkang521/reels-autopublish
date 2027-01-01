import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
def brush(a,b,g=.4):
    n=int((b-a)*m.sr); x=np.convolve(m.rng.standard_normal(n),np.ones(10)/10,'same')*(.6+.4*np.sin(2*np.pi*9*np.arange(n)/m.sr)); m.add_fast(x*np.sin(np.pi*np.arange(n)/n)**.5,a,gain=g)
brush(.1,2.7,.7); N(3.6,392,.25,.6); N(5.2,330,.25,.6)
for i in range(16): N(6.9+2*i/16,196*2**(i/10),.12,.2)
chord(9,(262,311,392),.2); chord(10,(110,165,220),.25); brush(10.2,13.4,.35); N(11.1,659,.25,1); chord(13.6,(262,330,392,523)); brush(14.2,15.7,.6)
m.write('audio.wav')
