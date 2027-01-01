"""이중 슬릿. 전자 하나하나의 착지점을 |ψ|² 확률로 뽑는다. 어느 슬릿인지 재면 간섭항이 사라진다."""
import json, numpy as np
D,a=4.5,1.0    # 슬릿 간격/폭 비
x=np.linspace(-2.2,2.2,4001); env=np.sinc(a*x*.55)**2; P1=env*np.cos(np.pi*D*x*.55)**2*2; P2=env
# 검산: 두 파동을 직접 더한 것과 식이 일치
k=2*np.pi*.55; s=np.linspace(-a/2,a/2,401); amp=sum(np.array([np.trapezoid(np.exp(1j*k*q*(s+c)),s) for q in x[::40]]) for c in (-D/2,D/2)); r=np.abs(amp)**2/2; assert np.allclose(r,P1[::40],atol=2e-3),abs(r-P1[::40]).max()
rg=np.random.default_rng(7); out={}
for n,P in (('wave',P1),('seen',P2)):
    c=np.cumsum(P);c/=c[-1]; X=np.interp(rg.random(9000),c,x); Y=rg.random(9000); out[n]=[[round(float(p),3),round(float(q),3)] for p,q in zip(X,Y)]
    h,_=np.histogram(X,80,(-2.2,2.2)); print(n,h[28:52]); out['h_'+n]=(P[::40]/P.max()).round(4).tolist()
print('first 40 hits look random:',np.round([p[0] for p in out['wave'][:12]],1)); json.dump(out,open('data.json','w'))
