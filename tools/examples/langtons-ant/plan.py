"""Per-frame timeline: step (fractional), camera rotation/zoom/center. Values only; scene.html just draws."""
import json, numpy as np
d=json.load(open('data.json')); P=np.array(d['pos']).reshape(-1,2).astype(float)
FPS=30; DUR=24.0; F=int(FPS*DUR); t=np.arange(F)/FPS
K=[(0,6),(3.0,40),(4.8,150),(7,700),(10,4000),(12.6,9500),(13.6,9940),(14.6,9990),(15.5,10150),(20.5,13400),(24,14300)]
kt=np.array([k[0] for k in K]); ks=np.log(np.array([k[1] for k in K])+20.0)
ls=np.interp(t,kt,ks)
# gaussian smoothing of log-step (keeps monotonic), edge padded
g=np.exp(-0.5*(np.arange(-15,16)/6.0)**2); g/=g.sum()
ls=np.convolve(np.pad(ls,15,mode='edge'),g,'valid')
step=np.exp(ls)-20.0; step[0]=6.0
assert np.all(np.diff(step)>0)
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
rot=np.radians(135)*ease((t-6.5)/9.0)
# camera fit: visited cells rotated, fit into box 880 x 1000 centred at (540, 960)
BW,BH=880,860
cx=np.zeros(F); cy=np.zeros(F); sc=np.zeros(F)
for i in range(F):
    n=int(step[i])+1; q=P[:n+1]
    c,s=np.cos(rot[i]),np.sin(rot[i])
    rx=q[:,0]*c-q[:,1]*s; ry=q[:,0]*s+q[:,1]*c
    w=rx.max()-rx.min()+7; h=ry.max()-ry.min()+7
    sc[i]=min(80.0,BW/w,BH/h)
    mx=(rx.max()+rx.min())/2; my=(ry.max()+ry.min())/2
    cx[i]=mx*c+my*s; cy[i]=-mx*s+my*c   # back to grid coords
def smooth(a,sig):
    k=np.exp(-0.5*(np.arange(-60,61)/sig)**2); k/=k.sum(); return np.convolve(np.pad(a,60,mode='edge'),k,'valid')
lsc=smooth(np.log(sc),12)
# never zoom in past the fit (avoid cropping): take min of smoothed and raw-fit lookahead
lsc=np.minimum(lsc, np.log(np.minimum.accumulate(sc[::-1])[::-1])*0+np.log(sc)+0.0)
lsc=smooth(lsc,5); sc=np.exp(lsc)
cx=smooth(cx,10); cy=smooth(cy,10)
d.update(fps=FPS,dur=DUR,step=[round(x,3) for x in step],rot=[round(x,5) for x in rot],
         sc=[round(x,3) for x in sc],cx=[round(x,3) for x in cx],cy=[round(x,3) for x in cy])
json.dump(d,open('data.json','w'))
for tt in [0,1,3,4.8,7,10,12.6,13.6,14.6,15.5,20.5,23.9]:
    i=min(F-1,int(tt*FPS)); print(tt,round(step[i]),round(sc[i],1),round(np.degrees(rot[i])))
