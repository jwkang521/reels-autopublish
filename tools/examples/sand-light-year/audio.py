import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=42.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for t,f in [(4.9, 784), (7.3, 659), (9.6, 523), (13.0, 392), (13.2, 587), (15.6, 330), (18.5, 294), (20.2, 440), (21.0, 587), (21.2, 784)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
