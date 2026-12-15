import json, numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=26.0; m=Mix(T); m.drone(base=55.0)
D=json.load(open('data.json')); sp=np.array(D['spread'])
# 퍼짐에 따라 화음이 흩어짐: 1초마다 음, 퍼짐 클수록 여러 음이 어긋나게
for s in range(26):
    f=int(s*30); spread=sp[min(f,len(sp)-1)]; k=int(min(6,1+np.log10(1+spread*10)*2))
    for j in range(k):
        det=1+ (j-k/2)*0.03*min(1,spread/30)
        m.add_fast(m.tone(330*det*(1.5 if j%2 else 1),0.5,1.2),s+0.03*j*min(1,spread/30),gain=0.12,pan=(j/(k or 1))-0.5)
m.add_fast(m.tone(220,0.9,2.0),7.8,gain=0.35)
m.add_fast(m.noise_hit(1.5,0.6,0.03),9.5,gain=0.5)
m.write('audio.wav')
