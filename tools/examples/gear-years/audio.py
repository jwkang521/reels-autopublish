import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
for k in range(int(T*8)):                            # 모터 축 톱니 8개, 초당 1바퀴
    u=k/8; g=.16 if not 4.8<u<8.9 else .05; m.add_fast(m.noise_hit(.05,.006,.7),u+.005,gain=g)
LT=[(3.3,0),(4.6,.3),(8.9,17.638)]
for n in range(1,18): u=np.interp(n,[q[1] for q in LT],[q[0] for q in LT]); N(u,147*2**(n/9),.22,.5,-.5+n/17); m.add_fast(m.noise_hit(.1,.02,.4),u,gain=.3)
boom(3.3,.5); chord(9.05,(98,147,196,294),.25); chord(10.7,(110,165),.25)
for i in range(22): N(11.1+i*.05,200*2**(i/8),.1,.08)
boom(12.2,1); chord(14,(196,247,294,392))
m.write('audio.wav')
