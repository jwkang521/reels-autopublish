import numpy as np, json
from audio_lib import Mix
T=26.0; m=Mix(T,seed=9); SR=m.sr; rng=np.random.default_rng(3)
m.drone(base=55.0,gains=(0.06,0.04,0.025,0.012))
def env(n,dec): x=np.arange(n)/SR; return np.exp(-x/dec)*np.minimum(1,x/0.002)
def clack(f=900,g=1.0,dec=0.05):  # metal disk landing on stack
    n=int(0.35*SR); x=np.arange(n)/SR
    s=(np.sin(2*np.pi*f*x)+0.5*np.sin(2*np.pi*f*2.41*x)+0.3*np.sin(2*np.pi*f*3.9*x))*np.exp(-x/dec)
    return g*(s+0.6*rng.standard_normal(n)*np.exp(-x/0.004))
def thud(f=70,g=1.0,d=1.6):
    n=int(d*SR);x=np.arange(n)/SR; return g*np.sin(2*np.pi*f*x*(1+1.2*np.exp(-x*12)))*np.exp(-x*2.2)
def whoosh(d,g):
    n=int(d*SR);w=rng.standard_normal(n);y=np.zeros(n);s=0;tt=np.linspace(0,1,n)
    for i in range(n): a=0.03+0.25*np.sin(np.pi*tt[i]); s+=a*(w[i]-s); y[i]=s
    return g*y*np.sin(np.pi*tt)/ (np.abs(y).max()+1e-9)
def riser(d,g,f0=150,f1=900):
    n=int(d*SR);x=np.arange(n)/SR;f=f0+(f1-f0)*(x/d)**2
    return g*np.sin(2*np.pi*np.cumsum(f)/SR)*(x/d)**2
def shimmer(d,g):
    n=int(d*SR);x=np.arange(n)/SR
    return g*sum(np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,k in ((1046.5,1.1),(1568,1.4),(2093,1.8)))*np.minimum(1,x*300)/3
A=m.add_fast
# A: 64-disk real time, 1 move per second (and loop tail)
for k in (1,2,3):
    a=k-1.35; A(clack(1300,0.25,0.03),a%T,0.5); A(clack(700,0.6,0.08),k-0.55,0.6); A(thud(60,0.25,0.5),k-0.55)
# B: 3 disks
for i in range(7): A(clack(820+40*i,0.5,0.06),3.25+i*0.4+0.32,pan=-0.2+0.06*i)
# C: 5 disks
sl=2.2/31
for i in range(31): A(clack(900+15*i,0.32,0.03),6.4+i*sl+0.85*sl,pan=0.3*np.sin(i))
# D: 10 disks blur: per-frame ratchet with rising pitch
for j in range(int(2.45*30)):
    t=9.1+j/30; A(clack(800+900*j/73,0.22,0.015),t,pan=0.4*np.sin(j*1.7))
A(riser(2.4,0.18,120,700),9.1)
for t,g in ((3.0,0.3),(6.2,0.25),(8.9,0.25),(12.0,0.3),(14.3,0.3),(20.8,0.3),(24.5,0.25)): A(whoosh(0.6,g),t-0.25)
for t in (3.0,6.2+2.4,11.55): pass
A(shimmer(1.2,0.25),8.6); A(shimmer(1.6,0.3),11.55)
for i in range(4): A(clack(500+120*i,0.4,0.1),12.1+i*0.32)
A(shimmer(1.4,0.35),13.35)
for i in range(3): A(clack(1100+150*i,0.35,0.05),15.6+i*0.35)
A(riser(1.4,0.3,100,1200),15.9)
for j in range(33): A(clack(1500,0.12,0.01),17.5+j/30)
A(thud(45,1.0,3.0),19.3); A(shimmer(2.5,0.4),19.3); A(clack(400,0.5,0.2),19.3)
A(riser(1.4,0.28,90,500),21.6); A(thud(50,0.7,2.2),23.05); A(shimmer(2.0,0.4),23.05)
m.out=np.tanh(m.out*1.2)
m.write('audio.wav')
print('ok')
