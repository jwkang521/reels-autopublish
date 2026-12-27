import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=16.0; m=Mix(T); m.drone(base=41.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
TICK=lambda t: m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
N(0,330,.3); N(.85,165,.35)
for t,f in zip([2.0,2.6,3.2,3.7,4.15,4.5,5.4],[98,123,165,196,262,330,392]): N(t+.3,f,.4,1.2)   # 큰 행성일수록 낮은 음
for t,f in [(5.75,139),(7.6,247),(8.9,523),(8.9,659),(8.9,784),(10,294),(10.6,220),(11.6,262),(14.1,330),(14.6,392)]: N(t,f)
m.write('audio.wav')
