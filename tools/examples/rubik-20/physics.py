"""루빅스 큐브. 상태 수 43,252,003,274,489,856,000, 20번이 꼭 필요한 '슈퍼플립'의 20수 풀이, 모서리 하나를 비틀면 불가능함을 확인."""
import json, math, numpy as np, itertools
N=math.factorial(8)*3**7*math.factorial(12)*2**11//2; assert N==43252003274489856000; print(N)
AX=dict(U=(1,1),D=(1,-1),R=(0,1),L=(0,-1),F=(2,1),B=(2,-1))
def rot(ax,deg):
    c,s=[(1,0),(0,1),(-1,0),(0,-1)][(deg//90)%4];M=np.eye(3,dtype=int);i,j=[(1,2),(2,0),(0,1)][ax];M[i,i]=c;M[i,j]=-s;M[j,i]=s;M[j,j]=c;return M
def mv(m):  # 면을 바깥에서 볼 때 시계 방향 90도
    ax,s=AX[m[0]];q={'':1,"2":2,"'":3}[m[1:]];return ax,s,(-90*s*q)%360
C=[p for p in itertools.product((-1,0,1),repeat=3) if any(p)]
new=lambda:{p:(np.array(p),np.eye(3,dtype=int)) for p in C}
def turn(S,m):
    ax,s,d=mv(m);M=rot(ax,d);return {k:((M@p,M@O) if p[ax]==s else (p,O)) for k,(p,O) in S.items()}
SF="U R2 F B R B2 R U2 L B2 R U' D' R2 F R' L B2 U2 F2".split();assert len(SF)==20
S=new()
for m in SF:S=turn(S,m)
ok=all((p==k).all() for k,(p,O) in S.items());fl=sum((O!=np.eye(3)).any() for k,(p,O) in S.items() if sum(map(abs,k))==2);cr=sum((O!=np.eye(3)).any() for k,(p,O) in S.items() if sum(map(abs,k))==3)
print('superflip: all pieces home',ok,'flipped edges',fl,'twisted corners',cr);assert ok and fl==12 and cr==0
for m in SF:S=turn(S,m)
assert all((p==k).all() and (O==np.eye(3)).all() for k,(p,O) in S.items() if sum(map(abs,k))>1);print('same 20 moves solve it')
# (가운데 조각의 제자리 회전은 단색이라 보이지 않아 제외)
# 모서리 비틀림 합(mod 3)은 어떤 회전에도 변하지 않는다
def tw(S):
    t=0
    for k,(p,O) in S.items():
        if sum(map(abs,k))==3:
            v=O@np.array([0,k[1],0]);ax=int(np.nonzero(v)[0][0]);   # 위/아래 색이 향한 축
            i=0 if ax==1 else (1 if ((ax==0)==(p.prod()>0)) else 2);t+=i
    return t%3
R=np.random.default_rng(1);names=[f+q for f in AX for q in('','2',"'")]
c=(1,1,1);P=np.array([[0,0,1],[1,0,0],[0,1,0]])            # (1,1,1) 축 120도
for start in(0,1):
    S=new()
    if start:S[c]=(S[c][0],P)
    t0=tw(S)
    for _ in range(4000):
        S=turn(S,names[R.integers(18)]);assert tw(S)==t0
    print('twist invariant start',t0,'after 4000 random turns',tw(S))
assert t0!=0
json.dump(dict(sol=SF,mv=[mv(m) for m in SF]),open('data.json','w'))
