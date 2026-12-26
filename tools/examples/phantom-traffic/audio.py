import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=16.0; m=Mix(T); m.drone(base=46.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
TICK=lambda t: m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for t,f in [(0,392),(1.1,294),(1.9,196),(2.2,147),(3.7,165),(5.7,294),(8.9,523),(8.9,659),(10.2,294),(11.9,196),(12.6,147),(13.6,220),(14.1,147),(14.4,330)]: N(t,f)
for k in range(9): N(2.2+k*.38,98,.12,.25)     # 정체 중 낮은 맥박
for k in range(9): N(12.4+k*.38,98,.12,.25)
m.write('audio.wav')
