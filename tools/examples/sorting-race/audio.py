import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=46.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
import json; a=json.load(open('data.json'))['a']
for i in range(0,100,2): m.add_fast(m.tone(220+6*a[i],0.06,0.15),0.45+1.95*i/100,gain=0.1)
for i in range(0,60): m.add_fast(m.tone(240+6*a[i],0.06,0.15),4.9+4.1*i/60,gain=0.09)
for i in range(0,80): m.add_fast(m.tone(240+7*sorted(a)[i],0.05,0.12),9.5+1.55*i/80,gain=0.07)
for i in range(26): m.add_fast(m.tone(220+6*a[i],0.05,0.12),16.3+0.1*i,gain=0.08)
for t,f in [(9.05,784),(9.05,988),(10.22,659),(11.1,523),(12.9,784),(13.4,392),(13.9,196),(16.2,330),(17.9,147),(18.4,294),(20.7,247),(21.4,370)]: m.add_fast(m.tone(f,1.0,2.2),t,gain=0.28)
m.write('audio.wav')
