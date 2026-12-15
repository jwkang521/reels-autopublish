"""루로 삼각형 드릴: 폭 1인 루로 삼각형을 정사각형 [0,1]^2 안에서 회전.
정폭이므로 어느 방향이든 폭=1 → 회전각 θ마다 최소 x,y가 0이 되게 평행이동하면 4면에 모두 닿는다(정확).
중심 궤적, 4면 접점, 쓸고 간 영역(볼록 껍질)과 넓이를 계산해 data.json으로 저장."""
import numpy as np, json, math
R3=math.sqrt(3)
def verts(th):
    a=th+np.radians([90,210,330]); return np.stack([np.cos(a),np.sin(a)],1)/R3
def support(th,phi):
    """방향 phi 에 대한 지지함수 h와 지지점(중심 기준). 정확한 구간식."""
    V=verts(th); u=np.array([math.cos(phi),math.sin(phi)])
    for i in range(3):
        ai=math.atan2(V[i,1],V[i,0])
        d=(phi-(ai+math.pi)+math.pi)%(2*math.pi)-math.pi
        if abs(d)<=math.pi/6: return V[i]@u+1, V[i]+u      # 꼭짓점 V_i 중심 반지름 1 호
    j=int(np.argmax(V@u)); return V[j]@u, V[j]             # 꼭짓점
def center(th):
    hx,_=support(th,math.pi); hy,_=support(th,-math.pi/2); return np.array([hx,hy])
def boundary(th,n=600):
    V=verts(th); pts=[]
    for i in range(3):
        ai=math.atan2(V[i,1],V[i,0])+math.pi
        for a in np.linspace(ai-math.pi/6,ai+math.pi/6,n,endpoint=False): pts.append(V[i]+[math.cos(a),math.sin(a)])
    return np.array(pts)
def cr(a,b): return a[0]*b[1]-a[1]*b[0]
def hull(P):
    P=P[np.abs(P-0.5).max(1)>0.44]
    P=P[np.lexsort((P[:,1],P[:,0]))]
    def half(P):
        h=[]
        for p in P:
            while len(h)>=2 and cr(h[-1]-h[-2],p-h[-2])<=1e-15: h.pop()
            h.append(p)
        return h
    lo=half(P); up=half(P[::-1]); return np.array(lo[:-1]+up[:-1])
def area(H): x,y=H[:,0],H[:,1]; return 0.5*abs(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1)))

# 1) 정폭 검증
ws=[support(t,p)[0]+support(t,p+math.pi)[0] for t in np.linspace(0,1,7) for p in np.linspace(0,math.pi,50)]
print('width min/max',min(ws),max(ws))
# 2) 중심 궤적 (회전 θ: 0→2π/3 이면 궤적 한 바퀴)
TH=np.linspace(0,2*math.pi,3601)
C=np.array([center(t) for t in TH])
c0=C-0.5; ang=np.unwrap(np.arctan2(c0[:,1],c0[:,0]))
print('center loops per drill turn',(ang[-1]-ang[0])/(2*math.pi),'(drill +1 turn CCW)')
print('center path half-width',np.abs(c0).max(), 'closed', np.abs(C[0]-C[1200]).max())
# 3) 접점: 4면 모두 접촉(벽까지 거리 0)
ok=max(max(abs(C[k,0]-support(t,math.pi)[0]), abs(1-(C[k,0]+support(t,0)[0])), abs(C[k,1]-support(t,-math.pi/2)[0]), abs(1-(C[k,1]+support(t,math.pi/2)[0]))) for k,t in enumerate(TH[:200]))
print('wall contact residual',ok)
# 4) 쓸고 간 영역
P=np.concatenate([boundary(t,300)+center(t) for t in TH[::3][:401]])
H=hull(P); A=area(H); exact=2*R3+math.pi/6-3
print('swept area',A,'exact',exact,'diff',A-exact, 'hull pts',len(H))
# 모서리: 정사각형 꼭짓점 (0,0)에서 영역까지 거리, 둥근 구간 길이
d=np.hypot(H[:,0],H[:,1]).min(); onwall=H[(H[:,1]<1e-6)&(H[:,0]<0.5)][:,0].min()
print('corner gap (diag)',d,'straight wall starts at x=',onwall)
# 영역 점을 균일 간격으로 재표본(그리기용)
TH2=np.linspace(0,2*math.pi/3,361)
Hs=hull(np.concatenate([boundary(t,240)+center(t) for t in TH2]))
json.dump({'hole':Hs.round(6).tolist(),'area':A,'exact':exact,'corner_gap':d,'wall_start':onwall,
           'center':C[::5].round(6).tolist()},open('data.json','w'))
print('saved',len(Hs))
