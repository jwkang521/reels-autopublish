import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=41.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for i in range(0,101,3): m.add_fast(m.tone(660+i*3,0.08,0.2),4.9+1.2*i/101,gain=0.08)
for i in range(0,72,3): m.add_fast(m.tone(440-i*2,0.08,0.2),13.1+1.4*i/72,gain=0.08)
for t,f in [(4.8,523),(7.0,392),(9.1,440),(10.55,196),(10.55,392),(12.8,330),(14.6,165),(16.2,294),(20.7,247),(21.5,370)]: m.add_fast(m.tone(f,1.0,2.2),t,gain=0.28)
for i in range(10): m.add_fast(m.tone(392*2**(i/12),0.4,0.9),17.5+i*.13,gain=0.2)
m.add_fast(m.tone(784,1.2,2.4),18.8,gain=0.3)
m.write('audio.wav')
