import json, numpy as np, sys
sys.path.insert(0,'.')
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=44.0)
D=json.load(open('data.json'))
STEP0,DUR=3.4,2.3
for i,g in enumerate(D['G']):
    t0=STEP0+i*DUR
    m.add_fast(m.tone(262,0.8,1.6),t0,gain=0.25)                 # 내 시계 1년
    n=int(min(g,40)); 
    for k in range(min(n,24)): m.add_fast(m.tone(784+40*i,0.08,0.2),t0+DUR*0.72*(k+1)/min(n,24),gain=0.08)  # 지구 시계 째깍
    m.add_fast(m.tone(392*1.12**i,0.7,1.6),t0+DUR*0.72,gain=0.25)
x=np.arange(int(2.0*m.sr))/m.sr
for i in range(5): m.add_fast(np.sin(2*np.pi*(80+60*i)*x*(1+x))*np.exp(-x/0.8)*0.5,STEP0+i*DUR,gain=0.12)
for t,f in [(15.3,523),(16.3,659),(19.1,440),(22.1,523),(22.6,784)]: m.add_fast(m.tone(f,0.7,1.8),t,gain=0.28)
m.write('audio.wav')
