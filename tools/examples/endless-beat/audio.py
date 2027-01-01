import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
def wrap(s,t,g,p=0):                                # 끝을 넘친 소리는 앞으로 감아 이음매 없이
    i=(int(t*m.sr)+np.arange(len(s)))%m.n; m.out[i,0]+=s*g*np.sqrt((1-p)/2); m.out[i,1]+=s*g*np.sqrt((1+p)/2)
m.out*=.5; x=np.arange(int(.22*m.sr))/m.sr; kick=np.sin(2*np.pi*(52*x+38*.03*(1-np.exp(-x/.03))*3))*np.exp(-x/.07); c=0
for k in range(D['K']):
    b=D['b']*2**k; tot=b*T/math.log(2)
    for j in range(int(round(tot))):
        t=T*math.log2(1+j/tot); v=k+t/T; a=math.sin(math.pi*v/D['K'])**2; c+=1
        wrap(kick+.35*m.noise_hit(.22,.012,.8),t,.9*a); wrap(m.tone(220*2**((v%1)*0+ (j%4)*3/12),.09,.25),t,.16*a,(-1)**j*.4)
print('hits',c)
m.write('audio.wav')
