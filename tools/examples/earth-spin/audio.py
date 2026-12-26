import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=17.0; m=Mix(T); m.drone(base=44.0)
for t,f in [(0.02,988),(0.8,659),(2.4,262),(4.3,330),(5.9,392),(7.4,494),(8.9,659),(9.1,988),(11.0,294),(11.6,587),(11.8,784),(13.9,523),(14.1,659)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
