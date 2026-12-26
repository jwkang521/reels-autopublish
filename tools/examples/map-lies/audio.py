import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=55.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
for k in range(24): N(.2+k*.12,660*2**(-k/20),.07,.3)                 # 그린란드가 줄어드는 소리
for k in range(14): N(3.5+k*.09,294*2**(k/14),.25,.4,(k%5-2)/3)
for t,f in [(6,330),(7.3,440),(7.3,554),(8.9,110),(9.9,165),(10.3,247),(11.8,220),(14.9,330),(14.9,494)]: N(t,f,.33)
for k in range(12): N(13.5+k*.11,330*2**(k/20),.08,.3)
m.write('audio.wav')
