import json, numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=49.0)
# 섞는 소리(0~2.9, 23~25): 짧은 잡음 타격 연속
for t in np.arange(0.0,2.9,0.045): m.add_fast(m.noise_hit(0.04,0.008,0.5),t,gain=0.12,pan=np.sin(t*7)*0.5)
for t in np.arange(23.0,25.0,0.045): m.add_fast(m.noise_hit(0.04,0.008,0.5),t,gain=0.12*min(1,(25-t)),pan=np.sin(t*7)*0.5)
dealT=[];t=2.9
for i in range(52):
    dealT.append(t); t+= 0.75 if i<3 else max(0.055,0.42*0.86**(i-3))
for i,t in enumerate(dealT): m.add_fast(m.noise_hit(0.05,0.012,0.6),t,gain=0.25,pan=-0.4+0.8*(i%9)/8); m.add_fast(m.tone(300+i*14,0.08,0.2),t,gain=0.06)
for t,f in [(9.5,196),(9.8,247),(14.2,294),(16.0,330),(19.9,392),(20.8,523)]: m.add_fast(m.tone(f,0.7,1.8),t,gain=0.33)
m.write('audio.wav')
