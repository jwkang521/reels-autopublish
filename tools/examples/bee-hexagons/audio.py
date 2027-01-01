import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
W={k:[q['w'] for q in D[k]] for k in D}
for j,(k,f) in enumerate((('tri',262),('sq',330),('hex',392))):
    for i,w in enumerate(W[k]): u=5.6*(w-4)/118; N(max(.01,u),f*(1+.5*i/54),.14,.12,(j-1)*.5); m.add_fast(m.noise_hit(.06,.01,.4),max(.01,u),gain=.15)
chord(5.7,(392,494,587,784),.2)
for i in range(18): N(7+2.5*i/18,196*2**(i/12),.1,.5)
chord(10,(110,165),.25); N(11.5,523,.25,.8); N(11.62,659,.2,.8); chord(13.6,(262,330,392,523))
m.write('audio.wav')
