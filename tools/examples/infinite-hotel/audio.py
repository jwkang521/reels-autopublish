import numpy as np, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=46.0)
for i in range(14): m.add_fast(m.tone(523*1.06**i,0.15,0.4),4.2+i*0.05+0.45,gain=0.10)   # n→n+1 연쇄
m.add_fast(m.tone(784,0.9,2.0),7.9,gain=0.28)                                          # 새 손님 입실
x=np.arange(int(1.4*m.sr))/m.sr; m.add_fast(np.sin(2*np.pi*60*x*(1+0.6*x))*np.exp(-x/0.7)*0.6,8.8,gain=0.2)  # 버스 도착
for i in range(14): m.add_fast(m.tone(392*1.06**i,0.15,0.4),10.8+i*0.05+0.5,gain=0.10)  # n→2n
m.add_fast(m.tone(659,0.9,2.0),13.2,gain=0.25)
for i in range(14): m.add_fast(m.tone(587*1.06**i,0.15,0.4),14.8+i*0.05+0.55,gain=0.10) # 승객 입실
for t,f in [(0.2,262),(17.5,523),(18.3,659),(20.9,392),(21.2,523),(21.5,784)]: m.add_fast(m.tone(f,0.9,2.0),t,gain=0.27)
m.write('/tmp/out/hotel.wav')
