import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=49.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for t in (3.15,3.6,4.05): m.add_fast(m.noise_hit(0.06,0.015),t,gain=0.4)
K=[(4.9,5),(6.3,8),(7.9,16),(9.5,32),(11.2,48),(13.0,64)]   # 칸이 찰 때마다 한 음(장면 KEY와 같음)
for (a,p),(b,q) in zip(K,K[1:]):
    for k in range(p+1,q+1): m.add_fast(m.tone(196*2**(k/24),0.25,0.6),a+(b-a)*(k-p)/(q-p),gain=0.13,pan=((k-1)%8-3.5)/8)
for t,f in [(13.2,196),(13.2,392),(15.6,147),(16.6,294),(18.3,330),(20.1,440),(21.4,587),(21.4,880)]: m.add_fast(m.tone(f,1.0,2.2),t,gain=0.3)
m.write('audio.wav')
