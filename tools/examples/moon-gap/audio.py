import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=41.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
TICK=lambda t: m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
N(0,220,.25)
for t in (3.25,3.75,4.25): TICK(t)
for t,f in zip([5,6,7,7.8,8.6,9.2,9.9],[98,123,165,196,262,330,392]): N(t+.2,f,.4,1.2)   # 큰 행성일수록 낮은 음
for t,f in [(10.5,139),(12.7,196),(13.4,247),(16,294),(18.4,523),(18.4,659),(20.8,262),(21.4,330),(22.2,392)]: N(t,f)
m.write('audio.wav')
