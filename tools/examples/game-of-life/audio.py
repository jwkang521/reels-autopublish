import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=55.0); D=json.load(open('data.json')); pop=D['pop']
SC=[0,3,5,7,10]; F=lambda n:196*2**((SC[n%5]+12*(n//5%3))/12)          # 세대별 점 개수 → 음높이
G=lambda u:0 if u<.35 else min(1103,int(1103*((u-.35)/7.85)**2.5+(u-.35)*4))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,1.5),t,gain=g,pan=p)
last=-1
for u in np.arange(.35,8.2,.1):
    g=G(u)
    if g!=last: N(u,F(pop[g]//9),.16,.35,(g%7-3)/5); last=g
for t,f in [(8.2,196),(8.2,294),(10,98),(14.2,147),(16.5,392),(16.5,587),(16.5,784)]: N(t,f,.35,1.4)
for k in range(12): N(10.3+k/3,784 if k%2 else 988,.13,.15,-.4+.07*k)     # 신호 펄스
for k in range(22): N(14.3+k*.1,880*2**(-k/14),.1,.25)
m.write('audio.wav')
