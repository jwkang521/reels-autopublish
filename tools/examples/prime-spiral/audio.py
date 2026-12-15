import numpy as np, math, json
from audio_lib import Mix
DUR=26.0; m=Mix(DUR); m.drone(base=55.0)
P=json.load(open('data.json'))['primes']
penta=[0,2,4,7,9,12,14,16,19,21]
# 0~3초: 소수가 원판 가장자리에 닿는 순간마다 맑은 음 (R=12→110 로그 보간과 같은 식)
k=0
for p in P:
    if p<=12: continue
    if p>=110: break
    t=3.0*math.log(p/12)/math.log(110/12)
    f=440*2**(penta[k%len(penta)]/12)*(2 if k>=len(penta) else 1)/2; k+=1
    m.add_fast(m.tone(f,0.35,1.2),t,0.22,pan=math.cos(p)*0.6)
for i,p in enumerate([2,3,5,7,11]): m.add_fast(m.tone(440*2**(penta[i]/12)/2,0.4,1.2),0.02+0.05*i,0.18,pan=math.cos(p)*0.6)
def whoosh(dur,up=True):
    n=int(dur*m.sr); x=np.linspace(0,1,n); e=np.sin(np.pi*x)**1.5
    w=m.rng.standard_normal(n); y=np.cumsum(w); y=y-np.convolve(y,np.ones(200)/200,'same')
    return y/np.abs(y).max()*e
m.add_fast(whoosh(5.2),3.2,0.25); m.add_fast(whoosh(4.8),13.0,0.3)
# 반전 순간: 낮은 종소리
for t,f in [(8.4,110),(10.3,164.8),(17.4,98),(22.1,130.8)]:
    m.add_fast(m.tone(f,2.2,4.0,((1,1),(2,0.5),(3,0.25),(4.2,0.1))),t,0.5)
m.write('audio.wav')
