"""충돌 블록과 π(Galperin 2003). 마찰 없는 완전 탄성 충돌 횟수를 정수 분수로 정확히 센다."""
import json, math
from fractions import Fraction as Q
def count(M):                                   # 정확한 유리수 계산
    v,V=Q(0),Q(-1);n=0
    while True:
        if v>V: v,V=((1-M)*v+2*M*V)/(1+M),((M-1)*V+2*v)/(1+M);n+=1   # 블록끼리(왼쪽 작은 블록이 더 빠르게 오른쪽)
        elif v<0: v=-v;n+=1
        else: return n
def events(M,x0=1.0,X0=2.0,V0=-1.0):            # 실제 시간 순서(부동소수)
    x,X,v,V,t=x0,X0,0.0,V0,0.0;E=[(0,x,X,v,V,'s')]
    while True:
        tb=(X-x)/(v-V) if v>V+1e-15 else math.inf; tw=x/-v if v<-1e-15 else math.inf
        if tb==tw==math.inf: return E
        d=min(tb,tw);x+=v*d;X+=V*d;t+=d
        if tb<=tw: v,V=((1-M)*v+2*M*V)/(1+M),((M-1)*V+2*v)/(1+M);k='b';X=x=(x+X)/2
        else: v=-v;x=0.0;k='w'
        E.append((t,x,X,v,V,k))
out={}
for M,want in [(1,3),(100,31),(10000,314),(1000000,3141)]:
    n=count(M);th=math.atan(1/math.sqrt(M));f=math.ceil(math.pi/th)-1
    print(M,n,f);assert n==f==want
    if M<=10000:
        e=events(M);assert len(e)-1==n
        for q in e: assert abs(M*q[4]**2+q[3]**2-M)<1e-6*M   # 에너지 보존 = 원 위의 점
        out[M]=[[round(z,7) if not isinstance(z,str) else z for z in q] for q in e]; print(' time of last',e[-1][0],'closest',min(q[2] for q in e))
json.dump(out,open('data.json','w'))
