# Pendulum wave: 15 pendulums, pattern cycle G=30 s, pendulum n makes N0+n full swings per cycle.
# Exact (nonlinear) pendulum: period T = 4*sqrt(L/g)*K(k), k=sin(theta0/2). Lengths are chosen so the
# REAL period at amplitude theta0 matches, not just the small-angle period. No damping/air drag.
import numpy as np, json
g=9.80665; G=30.0; N0=26; NP=15; TH0=np.radians(14.0)
def K(k):  # complete elliptic integral of 1st kind via AGM
    a,b=1.0,np.sqrt(1-k*k)
    for _ in range(40): a,b=(a+b)/2,np.sqrt(a*b)
    return np.pi/(2*a)
k=np.sin(TH0/2); Kk=K(k)
N=np.array([N0+n for n in range(NP)]); T=G/N
L=g*(T/(4*Kk))**2
Lsmall=g*(T/(2*np.pi))**2
# one-period waveform theta(phase), phase in [0,1), starting at +theta0 (release), via RK4 on unit pendulum
def rhs(s): return np.array([s[1],-np.sin(s[0])])   # g/L=1
Tu=4*Kk; n=200000; dt=Tu/n; s=np.array([TH0,0.0]); th=[s[0]]
for i in range(n):
    k1=rhs(s);k2=rhs(s+dt/2*k1);k3=rhs(s+dt/2*k2);k4=rhs(s+dt*k3); s=s+dt/6*(k1+2*k2+2*k3+k4); th.append(s[0])
th=np.array(th); print('closure error (rad):',th[-1]-TH0, 'min',th.min())
M=2048; wave=th[(np.arange(M)*n)//M]
for i in range(NP): print(f'{i:2d} swings/30s={N[i]} T={T[i]:.4f}s L={L[i]*100:.2f}cm (small-angle formula would give {Lsmall[i]*100:.2f}cm)')
json.dump({'G':G,'N':N.tolist(),'T':T.tolist(),'L':L.tolist(),'th0':TH0,'wave':wave.tolist()},open('data.json','w'))
