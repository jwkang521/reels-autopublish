import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=40.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for t,f in [(4.8, 196), (7.0, 392), (8.9, 440), (11.2, 523), (13.6, 784), (16.0, 659), (16.8, 988), (18.0, 294), (18.5, 392), (19.2, 494), (19.9, 784), (21.3, 587)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
