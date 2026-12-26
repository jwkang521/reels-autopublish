import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=17.0; m=Mix(T); m.drone(base=44.0)
for t,f in [(0.02,98),(1.35,65),(1.5,392),(2.4,262),(3.2,330),(5.6,294),(7.9,392),(9.3,131),(9.4,196),(11.0,587),(11.9,784),(12.0,988),(13.8,659),(14.0,784)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
