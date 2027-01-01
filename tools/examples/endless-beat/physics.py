"""끝없이 빨라지는 박자(리세 리듬). 층 k의 빠르기 b·2^(k+t/T), 17초 뒤 모든 층이 한 칸씩 옮겨 가 처음과 같아진다."""
import json, math
T=17;n=12;K=6;b=n*math.log(2)/T
ph=lambda k,t:b*2**k*T/math.log(2)*(2**(t/T)-1)
amp=lambda v:math.sin(math.pi*v/K)**2 if 0<v<K else 0
for k in range(K-1):
    d=ph(k,T)-ph(k+1,0); assert abs(d-round(d))<1e-9 and abs(b*2**(k+1)-b*2**k*2**(T/T))<1e-12 and abs(amp(k+1)-amp(k+1+0))<1e-12
def mean(t):   # 크기로 가중한 평균 빠르기(로그)
    s=[(amp(k+t/T),k+t/T) for k in range(K)]; return b*2**(sum(a*v for a,v in s)/sum(a for a,_ in s))
print('layer tempos at start (beats/s)',[round(b*2**k,2) for k in range(K)]); print('loudness-weighted tempo',[round(mean(t),4) for t in (0,4,8.5,13,17)])
json.dump(dict(T=T,K=K,n=n,b=b),open('data.json','w'))
