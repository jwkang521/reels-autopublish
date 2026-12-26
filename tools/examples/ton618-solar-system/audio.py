import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=17.0; m=Mix(T); m.drone(base=41.0)
for t,f in [(0.02,98),(0.5,82),(1.0,73),(1.5,65),(2.1,49),(3.0,330),(5.7,392),(7.6,523),(7.7,784),(10.8,294),(11.6,784),(11.8,988),(13.1,523),(14.9,392)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
