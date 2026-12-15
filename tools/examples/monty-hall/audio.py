import json, numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=52.0)
D=json.load(open('data.json'))
for t,f,g in [(0.0,392,0.3),(4.3,165,0.4),(5.6,330,0.3),(9.1,440,0.3),(10.4,659,0.4),(10.55,880,0.3),(21.1,392,0.3),(22.3,523,0.3),(23.0,784,0.35)]:
    m.add_fast(m.tone(f,0.6,1.6),t,gain=g)
for i in range(98): m.add_fast(m.noise_hit(0.03,0.006,0.5),6.8+2.0*i/98,gain=0.12,pan=-0.6+1.2*(i%10)/9)
# 판 진행 틱(앞 30판만, 승리 쪽 음)
def n_at(u):
    p=min(1,max(0,(u-12.3)/7.3)); return min(1000,int(p/0.2*10 if p<0.2 else 10+((p-0.2)/0.8)**1.6*990))
prev=0
for t in np.arange(12.3,19.7,1/240):
    n=n_at(t)
    for i in range(prev,min(n,40)):
        g=D['games'][i]; m.add_fast(m.tone(660 if g[4] else 440,0.08,0.2),t,gain=0.12,pan=0.5 if g[4] else -0.5)
    prev=n
m.write('audio.wav')
