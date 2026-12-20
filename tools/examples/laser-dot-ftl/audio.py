import json, numpy as np, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
here=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(os.path.join(here,'data.json')))
T=25.0; m=Mix(T); m.drone(base=38.0)
x=np.arange(int(0.5*m.sr))/m.sr; zap=np.sin(2*np.pi*(1800-2600*x)*x)*np.exp(-x/0.12)
for t in [0.6+k*1.6 for k in range(2)]+[24.6]: m.add_fast(zap,t,gain=0.12)
m.add_fast(m.tone(880,0.4,1.0),4.4,gain=0.2); m.add_fast(m.tone(1175,0.9,2.0),4.4+D['t_light'],gain=0.28)  # 빛 출발·도착
for t,f in [(8.1,330),(9.0,523),(9.5,784)]: m.add_fast(m.tone(f,0.9,2.0),t,gain=0.28)
m.add_fast(zap,11.4,gain=0.2); m.add_fast(m.tone(988,0.6,1.5),11.4+D['t_dot_ms']/1000*D['slow'],gain=0.3)
m.add_fast(m.tone(392,0.9,2.0),11.4+D['t_ph_ms']/1000*D['slow'],gain=0.25)
for k in range(12): m.add_fast(m.tone(1320,0.05,0.15),19.28+k*0.13,gain=0.06)
for t,f in [(16.4,294),(17.9,440),(19.7,587),(21.9,392),(22.4,659)]: m.add_fast(m.tone(f,0.9,2.0),t,gain=0.26)
m.write('/tmp/out/laser.wav')
