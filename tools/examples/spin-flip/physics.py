"""자니베코프 효과(테니스 라켓 정리). 오일러 방정식 + 자세(쿼터니언)를 RK4로 적분. T자 손잡이와 휴대폰."""
import json, numpy as np
def box(m,a,b,c,o=(0,0,0)):  # 반대각 관성(평행축 포함), 치수 a,b,c
    o=np.array(o); I=np.diag([b*b+c*c,a*a+c*c,a*a+b*b])*m/12; return I+m*(o@o*np.eye(3)-np.outer(o,o))
# T 손잡이(균일 밀도, 둥근 막대 = 원기둥): 가로대 x축 길이 2 지름 .36, 기둥 -y 방향 길이 1 지름 .36
def cyl(L,r,ax,o):
    m=np.pi*r*r*L; d=[m*(3*r*r+L*L)/12]*3; d[ax]=m*r*r/2; o=np.array(o,float); return m,o,np.diag(d)
parts=[cyl(2,.18,0,(0,0,0)),cyl(1,.18,1,(0,-.68,0))]
M=sum(p[0] for p in parts); com=sum(p[0]*p[1] for p in parts)/M
I=sum(p[2]+p[0]*(((p[1]-com)@(p[1]-com))*np.eye(3)-np.outer(p[1]-com,p[1]-com)) for p in parts)
IT=np.diag(I); print('T com',com,'I',IT)
IP=np.diag(box(1,71.5,147.6,7.8)); print('phone I',IP)
def qm(a,b): w,x,y,z=a;W,X,Y,Z=b; return np.array([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W])
def rot(q): w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def run(I,w0,T,dt=1e-3,every=10):
    def f(s): q,w=s[:4],s[4:]; return np.concatenate([.5*qm(q,np.array([0,*w])),np.cross(I*w,w)/I])
    s=np.array([1,0,0,0,*w0],float); Q=[];W=[];E0=(I*s[4:]**2).sum();L0=rot(s[:4])@(I*s[4:])
    for k in range(int(round(T/dt))+1):
        if k%every==0: Q.append([round(float(v),6) for v in s[:4]]);W.append(s[4:].copy())
        a=f(s);b=f(s+dt/2*a);c=f(s+dt/2*b);d=f(s+dt*c);s=s+dt/6*(a+2*b+2*c+d)
    print(' energy err',(I*s[4:]**2).sum()/E0-1,'L err',np.abs(rot(s[:4])@(I*s[4:])-L0).max()/np.linalg.norm(L0)); return Q,np.array(W)
ax=int(np.argsort(IT)[1]); print('T middle axis',ax); out={}
# T: 중간축으로 회전 + 1% 흔들림. 뒤집힘 = 중간축 성분 부호 변화
O=2*np.pi*1.6; w=[O*.012]*3; w[ax]=O; Q,W=run(IT,w,16); fl=[i*.01 for i in range(1,len(W)) if W[i][ax]*W[i-1][ax]<0]; print('T flips at',fl); out['T']=Q; out['flips']=fl; out['ax']=ax
for a in range(3):                                   # 휴대폰 세 축: 같은 1% 흔들림
    w=[O*.01]*3; w[a]=O; Q,W=run(IP,w,12); r=np.abs(W[:,a]/O).min(); print('phone axis',a,'flips',int((np.diff(np.sign(W[:,a]))!=0).sum()),'min comp',r); out['P%d'%a]=Q
# 시드 바꿔 확인(중간축은 어떤 작은 흔들림에도 뒤집힘)
rg=np.random.default_rng(1); pm=int(np.argsort(IP)[1]); print('phone middle',pm); out['pm']=pm
for s in range(4):
    for a in range(3):
        w=list(O*.01*rg.standard_normal(3)); w[a]=O; _,W=run(IP,w,12,every=20); n=int((np.diff(np.sign(W[:,a]))!=0).sum()); assert (n>0)==(a==pm),(s,a,n)
out['com']=[float(v) for v in com]; json.dump(out,open('data.json','w'))
