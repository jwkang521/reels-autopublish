import numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=26.0; m=Mix(T); m.drone(base=55.0)
# 라운드마다 원 개수만큼 화음이 쌓임(배음 수 증가)
for t0,n,dur in [(2.8,1,3.4),(6.6,5,3.4),(10.4,20,3.6),(14.4,200,7.0)]:
    k=min(8,1+int(np.log2(n)))
    for j in range(k): m.add_fast(m.tone(220*(j+1),dur*0.5/(1+j*0.3),dur),t0+j*0.05,gain=0.22/(1+j*0.5),pan=(j%3-1)*0.3)
for t,f in [(0.0,440),(21.8,523),(22.1,659),(22.4,784),(22.7,1047)]: m.add_fast(m.tone(f,0.8,2.0),t,gain=0.28)
m.write('audio.wav')
