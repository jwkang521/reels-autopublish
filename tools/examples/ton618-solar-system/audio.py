import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=36.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for t,f in [(4.7,659),(5.7,587),(7.0,523),(8.3,494),(10.5,440),(11.8,147),(11.9,220),(13.7,196),(16.1,392),(18.5,294),(20.0,392),(20.2,587),(20.4,784)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
