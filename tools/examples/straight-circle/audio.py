import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
w=2*math.pi*5/T; sc=[262,294,330,392,440,523,587,659]   # 점이 직선 끝에 닿을 때마다 한 음
for i in range(8):
    for k in range(-1,12):
        u=(math.pi*i/8+math.pi*k)/w
        if not 0<=u<T: continue
        on=u<3.2 or i==0 or (i==4 and u>6) or (i%2==0 and u>6.7) or u>7.4
        if on: N(u,sc[i]*(2 if u>13 else 1),.2,.35,.5*math.cos(math.pi*i/8))
chord(9.2,(131,196,262)); chord(13,(262,330,392,523,659))
m.write('audio.wav')
