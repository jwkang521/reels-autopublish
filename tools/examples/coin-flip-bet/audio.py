import json, numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=49.0)
def flip(t,g=0.25): m.add_fast(m.noise_hit(0.05,0.01,0.6),t,gain=g); m.add_fast(m.tone(1760,0.08,0.3),t+0.02,gain=g*0.5)
flip(0.1); flip(3.5); flip(4.4)
m.add_fast(m.tone(659,0.5,1.2),3.85,gain=0.3); m.add_fast(m.tone(330,0.5,1.2),4.75,gain=0.3)
m.add_fast(m.tone(392,0.7,1.6),5.4,gain=0.25)
# 1,000명 진행: 뒤로 갈수록 촘촘한 동전 소리
ts=7.4+7.2*np.sort(np.random.default_rng(3).random(120))**0.8
for t in ts: flip(t,0.06)
for t,f in [(15.6,784),(16.1,988),(16.6,330),(17.1,262),(18.8,220),(20.3,523),(22.3,659),(22.7,523)]: m.add_fast(m.tone(f,0.7,1.8),t,gain=0.28)
m.write('audio.wav')
