import json, numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=46.0)
tHit=3.2+np.sqrt(2*(1250-8-760)/340)
# 덫 윙 소리 0~3.2, 끄는 소리
for k in range(6): m.add_fast(m.tone(220,0.4,0.8),k*0.55,gain=0.05)
m.add_fast(m.tone(110,0.3,0.6),3.2,gain=0.2)
# 폭발: 저음 쿵 + 잡음
x=np.arange(int(3.0*m.sr))/m.sr
boom=np.sin(2*np.pi*(38+30*np.exp(-x*3))*x)*np.exp(-x/0.9)
m.add_fast(boom,tHit,gain=0.9); m.add_fast(m.noise_hit(1.6,0.45,0.08),tHit,gain=0.8)
for t,f in [(5.6,392),(6.8,523),(8.0,659)]: m.add_fast(m.tone(f,0.7,1.6),t,gain=0.25)
for i in range(5): m.add_fast(m.tone(330*1.26**i,0.5,1.2),9.4+i*1.25,gain=0.22+0.06*(i==4))
for t,f in [(18.3,523),(19.0,587),(19.7,659),(20.5,784),(22.1,523),(22.6,784)]: m.add_fast(m.tone(f,0.7,1.8),t,gain=0.28)
m.write('audio.wav')
