import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=41.0)
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,2.2),t,gain=g,pan=p)
# 바다 소리: 저역 잡음의 크기를 파도 크기에 맞춘다(0~2.8초 상승, 13초부터 가라앉음)
R=np.random.default_rng(3); w=R.standard_normal(m.n); S=np.fft.rfft(w); f=np.fft.rfftfreq(m.n,1/m.sr); S*=1/(1+(f/260)**2)*(f>30); s=np.fft.irfft(S,m.n); s/=np.abs(s).max()
e=np.interp(m.t,[0,1,2.8,4,7.5,7.9,12.8,13.2,15,17],[.12,.3,1.0,.6,.45,.1,.12,.5,.18,.12]); m.out+=(s*e*.9)[:,None]
for k in range(30): N(8.7+k*.075,330*2**((k*7%24)/12),.05,.4,(k%5-2)/3)      # 작은 파도들
for t,f in [(5,147),(7.7,98),(11.0,392),(11.0,523),(14.1,220),(14.7,330)]: N(t,f,.35)
m.write('audio.wav')
