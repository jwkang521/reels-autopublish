import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=17.0; m=Mix(T); m.drone(base=49.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
TICK=lambda t: m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
for a,b in [(0,2.3),(2.3,3.8),(3.8,5.2),(5.2,6.9),(6.9,8.2)]:   # 정렬·뺄셈·결과
    L=b-a; TICK(a+.02); TICK(a+L*.3); N(a+L*.62,330 if b<6 else 523,.32)
for k in range(8): N(8.3+k*.22,196*2**(k/6),.2,.5)
for k in range(6): N(11.6+k*.42,[330,415,370,277][k%4],.25,.4)     # 끝나지 않는 고리
for t,f in [(10.2,587),(11.4,147),(14.4,247),(14.9,370)]: N(t,f)
m.write('audio.wav')
