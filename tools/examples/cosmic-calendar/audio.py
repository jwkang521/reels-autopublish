import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=17.0; m=Mix(T); m.drone(base=49.0)
for t,f in [(0.02,262),(2.1,523),(2.6,262),(4.2,392),(6.4,440),(8.5,587),(10.0,659),(11.1,988),(11.3,294),(12.6,523),(13.2,784),(13.4,988),(14.7,523)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
