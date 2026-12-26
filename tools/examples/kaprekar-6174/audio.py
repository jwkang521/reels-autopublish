import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=49.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
TICK=lambda t: m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
N(0,196,.25)
for t in (3.25,3.75,4.25): TICK(t)
for a,b in [(4.9,8.3),(8.3,10),(10,11.6),(11.6,13.2),(13.2,15.6)]:   # 정렬·뺄셈·결과
    L=b-a; TICK(a+L*.12); TICK(a+L*.3); N(a+L*.62,330 if b<13 else 523,.32)
for k in range(8): N(16.1+k*.32,196*2**(k/6),.2,.5)
for t,f in [(15.7,294),(18.9,587),(20.7,247),(21.2,370)]: N(t,f)
m.write('audio.wav')
