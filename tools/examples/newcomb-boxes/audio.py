import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=44.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
TICK=lambda t: m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
N(0,185,.3)
for t in (10.55,11.05,11.55): TICK(t)
for k in range(24): N(12.8+k*.05,392*2**(k/24),.06,.2,(k%5-2)/3)
for t,f in [(3.1,220),(4.3,277),(6.4,370),(8.6,139),(14,440),(14.9,554),(16.3,220),(17.5,330),(19.3,294),(20.3,392),(22.3,247),(22.7,370)]: N(t,f)
m.write('audio.wav')
