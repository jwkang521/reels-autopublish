import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
K=[(0,1),(2.6,6),(8.9,29)]                   # scene.html 과 같은 표
for n in range(2,30):
    u=np.interp(n,[k[1] for k in K],[k[0] for k in K]); f=1500*2**(-(n-1)/7.5); m.add_fast(m.noise_hit(.2,.01+.004*n,max(.05,.8-.027*n))*(.6+.04*n),u,gain=.5); N(u,f,.22,.1+.02*n,-.3+.02*n)
boom(9.95,1.1)
for i in range(28): N(10.7+2.3*i/28,90*2**(i/8),.05,.15)
chord(10.65,(147,220)); chord(13.75,(262,330,392,523))
m.write('audio.wav')
