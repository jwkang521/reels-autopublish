import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=17.0; m=Mix(T); m.drone(base=41.0)
for t,f in [(0.02,262),(1.5,988),(1.6,1175),(2.7,330),(4.4,392),(6.0,440),(7.6,523),(9.0,784),(9.1,988),(10.9,294),(12.7,392),(12.8,523),(14.0,659),(14.2,784)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
