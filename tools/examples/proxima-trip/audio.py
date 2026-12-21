import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=41.0)
S0,DUR=4.8,1.9
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for i,f in enumerate([330,392,440,523,880]): m.add_fast(m.tone(f,0.9,2.0),S0+i*DUR+0.1,gain=0.28)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t,f in [(14.4,659),(16.9,294),(17.2,392),(19.3,523),(19.5,784)]: m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
