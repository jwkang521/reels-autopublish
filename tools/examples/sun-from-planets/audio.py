import json, numpy as np, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=41.0)
S0,DUR=3.0,1.9
notes=[784,698,659,587,523,440,392,330]  # 멀어질수록 낮게
for i,f in enumerate(notes): m.add_fast(m.tone(f,0.9,2.0),S0+i*DUR+0.1,gain=0.28)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t,f in [(18.3,220),(20.3,523),(20.6,659),(22.3,392),(22.6,587)]: m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.write('audio.wav')
