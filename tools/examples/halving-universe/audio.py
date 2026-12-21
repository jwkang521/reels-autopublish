import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=41.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for i in range(3): m.add_fast(m.noise_hit(0.08,0.02),4.6+i*0.73,gain=0.5); m.add_fast(m.tone(659,0.5,1.2),4.65+i*0.73,gain=0.2)
for t,f in [(7.5,784),(8.7,740),(9.4,698),(10.8,659),(12.3,587),(13.0,523),(13.6,494),(15.0,392),(18.6,262),(18.7,330),(21.0,392),(21.6,587),(21.8,784)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.27)
m.write('audio.wav')
