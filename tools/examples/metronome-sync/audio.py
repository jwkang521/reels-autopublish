import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.04,.03,.02,.01)); D=json.load(open('data.json')); WC=11
S1=lambda u: u*2.2 if u<2.4 else 5.28+((u-2.4)/4.6)**2*95 if u<7 else 100.28          # scene.html 과 같은 식
def ph(q,s): s=min(s,119.99); k=int(s); f=s-k; return np.array(q['p'][k])*(1-f)+np.array(q['p'][k+1])*f
def P(u): return ph(D['free'],S1(u)) if u<9.6 else ph(D['bolt'],(u-9.6)*14) if u<12.4 else np.array(D['hour']['p']) if u<14.2 else ph(D['free'],118)
cl=[m.noise_hit(.03,.006,.5)*.7+m.tone(f,.02,.03) for f in (1500,1620,1740,1860)]
du=1/240; us=np.arange(0,T,du); prev=None; n=0
for u in us:
    c=np.floor((WC*u+P(u))/np.pi)                # 양끝에 닿을 때마다 딱
    if prev is not None and not any(abs(u-b)<du*1.5 for b in (9.6,12.4,14.2)):
        for j in np.nonzero(c>prev)[0]: m.add_fast(cl[j%4],u+(j%7)*.0004,gain=.05,pan=(j%10-4.5)/6); n+=1
    prev=c
print('ticks',n)
for t,f in [(7,392),(9.6,110),(14.2,262),(14.2,392),(14.2,523)]: m.add_fast(m.tone(f,1,2),t,gain=.6)
m.write('audio.wav')
