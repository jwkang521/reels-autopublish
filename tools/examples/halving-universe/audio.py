import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=17.0; m=Mix(T); m.drone(base=44.0)
for t,f in [(0.02,262),(1.4,294),(3.2,330),(4.6,370),(6.1,440),(7.2,494),(7.8,554),(8.5,659),(9.6,740),(11.0,988),(12.3,294),(13.4,784),(13.6,988),(15.0,523),(15.7,330)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
