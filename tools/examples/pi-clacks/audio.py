import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
M={'1':[[0,.75],[2.7,3.35]],'100':[[2.9,.7],[5.6,4.3]],'10000':[[5.8,.75],[6.6,1.72],[9.2,2.32],[9.62,7.95],[10,8.3]]}   # scene.html 과 같은 표
b=m.tone(1175,.05,.12)+m.noise_hit(.12,.008,.7)*.5; w=m.tone(784,.05,.12)+m.noise_hit(.12,.008,.7)*.5
for k,t in M.items():
    c=0
    for e in D[k][1:]:
        u=np.interp(e[0],[q[1] for q in t],[q[0] for q in t]); g=.55 if k!='10000' else .28; m.add_fast(b if e[5]=='b' else w,u,gain=g,pan=-.3 if e[5]=='w' else .1); c+=1
    print(k,c)
N=lambda t,f,g=.3,d=1.0: m.add_fast(m.tone(f,d,2.2),t,gain=g)
for t,f in [(10.1,294),(10.25,330),(10.4,392),(11.5,110),(11.5,523),(11.5,659),(15,147),(15.3,220)]: N(t,f)
for i in range(31): N(13.2+1.4*(i+1)/31,330*2**(i/24),.08,.3)
m.write('audio.wav')
