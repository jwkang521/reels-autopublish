"""유령 정체: 22대·230 m 원형 도로(Sugiyama 외 2008 실험 조건)를 IDM 추종 모형으로 계산.
200초 뒤 0번 차만 FollowerStopper(Stern 외 2018 방식)로 9.4 km/h 정속·안전거리 주행, 380초에 다시 보통 운전(IDM)으로 복귀 → 정체 재발."""
import numpy as np, json
def sim(T,tc,seed,toff=1e9,U=2.6,a=0.8,N=22,L=230.,dt=0.02,v0=39/3.6,Th=1.0,s0=2.0,b=2.0,l=4.5,noise=0.036):
    R=np.random.default_rng(seed); x=np.arange(N)*L/N; v=np.full(N,3.0); X=[];V=[];mg=9
    for k in range(int(round(T/dt))):
        t=k*dt; gap=(np.roll(x,-1)-x)%L-l; mg=min(mg,gap.min()); vl=np.roll(v,-1)
        ss=s0+np.maximum(0,v*Th+v*(v-vl)/(2*np.sqrt(a*b)))
        ac=a*(1-(v/v0)**4-(ss/gap)**2)+noise*R.standard_normal(N)/np.sqrt(dt)
        if tc<t<toff:
            dv=min(vl[0]-v[0],0); d1=2.5+dv*dv/3; d2=3.25+dv*dv/2; d3=4+dv*dv; g=gap[0]; w=min(max(vl[0],0),U)
            vc=0 if g<d1 else w*(g-d1)/(d2-d1) if g<d2 else w+(U-w)*(g-d2)/(d3-d2) if g<d3 else U
            ac[0]=np.clip(1.5*(vc-v[0]),-3,1)
        v=np.maximum(0,v+ac*dt); x=x+v*dt
        if k%10==0: X.append(x.copy());V.append(v.copy())
    return np.array(X),np.array(V),mg
if __name__=='__main__':
    for seed in (2,3,4,5,1):       # 시드가 달라도 같은 결론인지
        X,V,mg=sim(640,200,seed,380); k=V*3.6; j=slice(850,1000); c=slice(1800,1900)
        print(seed,'min gap',round(mg,2),'jam mean/min/max',k[j].mean().round(1),k[j].min().round(2),k[j].max().round(1),'calm',k[c].mean().round(1),k[c].min().round(1),k[c].max().round(1))
        e=slice(2850,3200); print('   after gold gives up: min',k[e].min().round(2),'first stop at',next(i*.2 for i in range(1900,3200) if V[i].min()<.14))
        assert k[e].min()<.5                      # 반전: 380초에 다시 앞차를 쫓으면 정체 재발
        assert mg>1 and k[j].min()<.5 and k[c].min()>4 and k[c].mean()>k[j].mean()
    i=np.arange(800,1000)          # 정체(가장 느린 차 위치)의 이동 속도: 위상 언랩 후 직선 맞춤
    w=np.clip(2-V[i],0,None); ph=np.unwrap(np.angle((w*np.exp(2j*np.pi*X[i]/230)).sum(1))); s=np.polyfit(i*.2,ph*230/2/np.pi,1)[0]*3.6
    print('jam speed km/h',s); assert s<-3
    json.dump(dict(dt=.2,X=np.round(X,2).tolist(),V=np.round(V,2).tolist(),jam=s),open('data.json','w'))
