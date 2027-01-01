"""클라드니 무늬: 네 변이 자유로운 정사각 강판(24 cm, 1 mm)의 고유 진동을 리츠법으로 계산."""
import json, numpy as np
from numpy.polynomial import legendre as Lg
nu=.3; 
def solve(N):
    x,w=Lg.leggauss(56); V=[[],[],[]]
    for n in range(N):
        c=np.zeros(n+1);c[n]=np.sqrt((2*n+1)/2)
        for d in range(3): V[d].append(Lg.legval(x,Lg.legder(c,d) if d else c))
    V=[np.array(v) for v in V]; I=lambda a,b:(V[a]*w)@V[b].T
    M0=I(0,0);K2=I(2,2);K1=I(1,1);X=I(2,0)
    K=np.kron(K2,M0)+np.kron(M0,K2)+nu*(np.kron(X,X.T)+np.kron(X.T,X))+2*(1-nu)*np.kron(K1,K1)
    l,v=np.linalg.eigh((K+K.T)/2); return np.sqrt(np.maximum(l,0))*4,v          # 변 길이 2 → λ=ωa²√(ρh/D)
N=24; lam,vec=solve(N); l2,_=solve(21); print('lowest',lam[3:9].round(2),'(known 13.47 19.60 24.27 34.8 34.8 61.1)')
assert np.allclose(lam[3:6],[13.468,19.596,24.27],atol=.02) and np.allclose(lam[3:60],l2[3:60],rtol=3e-3)
E,rho,h,a=200e9,7850,1e-3,.24; f=lam/(2*np.pi*a*a)*h*np.sqrt(E/(12*rho*(1-nu*nu)))
g=np.linspace(-1,1,81); L=np.array([Lg.legval(g,np.eye(N)[n]*np.sqrt((2*n+1)/2)) for n in range(N)]); out=[]
for i in range(3,75):
    w=np.einsum('ij,ix,jy->xy',vec[:,i].reshape(N,N),L,L); w/=np.abs(w).max()
    sym=np.allclose(w,w[::-1],atol=1e-5) and np.allclose(w,w[:,::-1],atol=1e-5); d=np.allclose(abs(w),abs(w.T),atol=1e-5)
    if sym and d: out.append(dict(i=i,f=round(float(f[i]),1),w=np.round(w,3).tolist())); print(i,round(lam[i],1),round(f[i],1),'Hz')
json.dump([o for o in out if o['i'] in (16,21,34,38,51)],open('data.json','w'))
