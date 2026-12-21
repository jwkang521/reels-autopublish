import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=36.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t,f in [(3.1,659),(4.2,587),(5.8,523),(7.2,494),(9.6,440),(11.0,147),(11.1,220),(13.0,196),(15.7,392),(19.1,784),(22.6,330),(22.9,494)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
