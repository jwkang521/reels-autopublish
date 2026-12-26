import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=46.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
TICK=lambda t: m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
D=json.load(open('data.json')); N(0,147,.3)
for t in (3.25,3.75,4.25): TICK(t)
for t,f in [(4.9,392),(7.6,330),(9.6,196),(11.7,165),(12.4,147),(15.5,294),(16.2,392),(18.3,523),(20.8,392),(21.3,587),(22,494)]: N(t,f)
for k in range(16): N(9.6+k*.36,98,.12,.25)     # 정체 중 낮은 맥박
m.write('audio.wav')
