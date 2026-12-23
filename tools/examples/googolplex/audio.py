import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=41.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for i in range(0,101,3): m.add_fast(m.tone(660+i*3,0.08,0.2),5.1+1.6*i/101,gain=0.08)
for i in range(0,72,3): m.add_fast(m.tone(440-i*2,0.08,0.2),14.9+1.8*i/72,gain=0.08)
for t,f in [(4.9,523),(7.8,392),(10.5,440),(12.5,196),(14.2,330),(16.8,165),(18.4,294)]: m.add_fast(m.tone(f,1.0,2.2),t,gain=0.28)
for i in range(10): m.add_fast(m.tone(392*2**(i/12),0.4,0.9),20.0+i*.16,gain=0.2)
m.add_fast(m.tone(784,1.2,2.4),21.65,gain=0.3)
m.write('audio.wav')
