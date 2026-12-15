import numpy as np, json, sys
def brentq(f,a,b):
    for _ in range(200):
        m=(a+b)/2
        if f(a)*f(m)<=0: b=m
        else: a=m
    return (a+b)/2
g = 9.81
K = 5/7   # solid ball rolling without slipping: v = sqrt(2*g*K*y)
geff = g*K
X, Y = 1.0, 0.5   # metres: finish B is 1.0 m right, 0.5 m down

def cyc_theta(ratio):
    return brentq(lambda th: (th-np.sin(th))/(1-np.cos(th)) - ratio, 0.1, 2*np.pi-1e-6)
TH = cyc_theta(X/Y); R = Y/(1-np.cos(TH))

def path_line(n):
    u=np.linspace(0,1,n); return np.c_[u*X, u*Y]
def path_cyc(n):
    th=np.linspace(0,TH,n); return np.c_[R*(th-np.sin(th)), R*(1-np.cos(th))]
def path_dive(n):
    # "steep dive": quarter-ellipse-like drop that hugs the vertical then runs flat
    a=np.linspace(0,np.pi/2,n); p=0.55
    x = X*(1-np.cos(a))**1.0; y = Y*np.sin(a)**p
    return np.c_[x,y]

def timing(P):
    d=np.diff(P,axis=0); ds=np.hypot(d[:,0],d[:,1])
    s=np.r_[0,np.cumsum(ds)]
    ymid=(P[1:,1]+P[:-1,1])/2
    # exact for each straight segment under constant accel: dt = 2 ds/(v0+v1)
    v=np.sqrt(2*geff*np.maximum(P[:,1],0))
    dt=2*ds/(v[1:]+v[:-1])
    t=np.r_[0,np.cumsum(dt)]
    return s,t

N=200000
res={}
for name,f in [("line",path_line),("cycloid",path_cyc),("dive",path_dive)]:
    P=f(N); s,t=timing(P); res[name]=(P,s,t)
    print(f"{name:8s} length={s[-1]:.4f} m  time={t[-1]:.4f} s  maxdepth={P[:,1].max():.3f}")
# analytic checks
L=np.hypot(X,Y)
print("analytic line   ", np.sqrt(2*L*L/(geff*Y)))
print("analytic cycloid", TH*np.sqrt(R/geff), "theta_end",TH,"R",R)
if len(sys.argv)>1:
    out={"X":X,"Y":Y,"R":R,"TH":TH,"g":g,"K":K,"paths":{}}
    for k,(P,s,t) in res.items():
        idx=np.linspace(0,len(P)-1,1500).astype(int)
        out["paths"][k]={"pts":np.round(P[idx],5).tolist(),"t":np.round(t[idx],6).tolist(),"s":np.round(s[idx],5).tolist(),"T":float(t[-1]),"L":float(s[-1])}
    # tautochrone: release from different theta0 on full cycloid half (theta in [0,pi]) -> time to bottom = pi*sqrt(R/geff)
    out["taut_T"]=float(np.pi*np.sqrt(R/geff))
    json.dump(out,open(sys.argv[1],"w"))
