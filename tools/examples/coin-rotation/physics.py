# Coin rotation paradox: exact kinematics + per-frame state + verification.
import numpy as np, json
T=23.0; FPS=30; r=1.0
TAU=2*np.pi

def prof(D,a,b,n=4000):
    """normalized distance f(s) in [0,1] for s in [0,1], smooth ramp-up a and ramp-down b (fractions of D)."""
    s=np.linspace(0,1,n)
    sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    v=np.ones(n)
    if a>0: v*=sm(s/a)
    if b>0: v*=sm((1-s)/b)
    c=np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2)]); return s,c/c[-1]
def seg(u,u0,u1,a,b):
    s,c=prof(u1-u0,a,b); return float(np.interp((u-u0)/(u1-u0),s,c))
def eio(x):
    x=min(max(x,0),1); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2

# track geometry: curve with curvature k=(1-m)/R starting at anchor (0,R) heading +x, bending clockwise
def track(s,m,R):
    k=(1-m)/R
    if k<1e-9: P=np.array([s,R]); n=np.array([0.0,1.0])
    else: P=np.array([np.sin(k*s)/k, R-(1-np.cos(k*s))/k]); n=np.array([np.sin(k*s),np.cos(k*s)])
    return P,n,k
def coin(p,m,R):
    P,n,k=track(p,m,R); C=P+r*n; phi=p/r+k*p   # clockwise rotation angle of the rolling coin
    return C,phi,P

def state(u):
    w=u-T if u>=21.0 else u
    st=dict(m=0.0,R=1.0,p=0.0,seg='main',cnt_base=0.0)
    L1=TAU*1.0
    if w<3.8: st['p']=np.pi*seg(w,-0.6,3.8,0.14,0.32) if w>-0.6 else 0.0
    elif w<5.2: st['p']=np.pi
    elif w<8.0: st['p']=np.pi+np.pi*seg(w,5.2,8.0,0.14,0.3)
    elif w<9.4: st['p']=L1
    elif w<10.8: st.update(seg='unroll',m=eio((w-9.4)/1.2),p=0.0)
    elif w<13.4: st.update(seg='flat',m=1.0,p=L1*seg(min(w,13.0),10.8,13.0,0.18,0.25))
    elif w<14.8: st.update(seg='curl',m=1-eio((w-13.4)/1.4),p=L1)
    elif w<17.4: st.update(seg='formula',p=L1)
    elif w<18.1: st.update(seg='grow',R=1+2*eio((w-17.4)/0.7),p=0.0)
    elif w<20.9: st.update(seg='bonus',R=3.0,p=TAU*3*seg(min(w,20.3),18.1,20.3,0.15,0.22))
    else:       st.update(seg='shrink',R=3-2*eio((w-20.9)/0.8),p=0.0)
    if w>=21.0-T and w<-0.6: st['p']=0.0
    C,phi,P=coin(st['p'],st['m'],st['R'])
    st.update(cx=C[0],cy=C[1],phi=phi,spins=phi/TAU,w=w)
    return st

frames=[state(f/FPS) for f in range(int(T*FPS))]
# ---- verification ----
def noslip(m,R,p0,p1,N=2000):
    ps=np.linspace(p0,p1,N); dp=ps[1]-ps[0]; worst=0
    for p in ps[1:-1]:
        C0,f0,_=coin(p-dp/2,m,R); C1,f1,_=coin(p+dp/2,m,R); _,_,P=coin(p,m,R); C,_,_=coin(p,m,R)
        v=(C1-C0)/dp; om=-(f1-f0)/dp; rel=P-C          # omega (CCW positive)
        vc=v+om*np.array([-rel[1],rel[0]]); worst=max(worst,np.linalg.norm(vc))
    return worst
print('no-slip max contact speed (per unit path): main',noslip(0,1,0,TAU),' flat',noslip(1,1,0,TAU),' R=3',noslip(0,3,0,TAU*3))
print('main lap spins:',coin(TAU,0,1)[1]/TAU,' (R+r)/r =',(1+1)/1)
print('halfway spins:',coin(np.pi,0,1)[1]/TAU)
print('flat spins:',coin(TAU,1,1)[1]/TAU,' after curl:',coin(TAU,0,1)[1]/TAU)
print('R=3 spins:',coin(TAU*3,0,3)[1]/TAU,' (R+r)/r =',(3+1)/1)
# loop continuity check
a,b=state(0.0),state(T-1/FPS); print('seam p:',b['p'],'->',a['p'], ' step',a['p']-b['p'], ' typical step',state(1/FPS)['p']-a['p'])
json.dump([{k:(round(v,6) if isinstance(v,float) else v) for k,v in s.items()} for s in frames],open('state.json','w'))
print('frames',len(frames))
