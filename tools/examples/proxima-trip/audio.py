import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=41.0)
S0,DUR=3.0,2.1
for i,f in enumerate([330,392,440,523,659,880]): m.add_fast(m.tone(f,0.9,2.0),S0+i*DUR+0.1,gain=0.28)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t,f in [(15.8,392),(17.9,294),(20.3,784),(20.6,988),(22.7,523),(23.0,659)]: m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
