"""커지는 도미노(1.5배씩). 높이·에너지 계산 + 접촉 기하 + 1.5배 도미노가 실제로 넘어가는지 에너지 검사."""
import json, math
R=1.5; H1=5e-3; A=.12; G=.6          # 비율, 첫 높이(m), 두께/높이, 간격/높이(왼쪽 도미노 기준)
g=9.81; rho=1200; dep=.5             # 수지 밀도, 깊이/높이
H=lambda n:H1*R**(n-1)
for n in (1,13,15,25,26,28,29): print(n,round(H(n),4),'m')
assert H(28)<381<H(29)               # 엠파이어 스테이트 지붕 381 m
h=H1
for _ in range(28): h*=1.5
assert abs(h-H(29))<1e-9
m=lambda n:rho*A*dep*H(n)**3
push=lambda n:m(n)*g/2*(math.hypot(H(n),A*H(n))-H(n))   # 세워진 도미노를 균형점까지 미는 데 필요한 일
rel=lambda n:m(n)*g*(H(n)/2-A*H(n)/2)                   # 서 있다가 눕는 동안 풀리는 에너지
print('push #1 J',push(1),' release #29 J',rel(29),'kt',rel(29)/4.184e12,' ratio',rel(29)/push(1),' per step',rel(5)/rel(4))
# 접촉 기하: 도미노 i 윗 모서리가 i+1 왼쪽 면에 닿는 각 (높이 1, 다음 1.5)
def gap(ti,tj): # i: 높이1, 회전축 0. j: 축 = G + 1.5*A
    Px=G+R*A; cx,cy=math.sin(ti),math.cos(ti); return -(cx-Px)*math.cos(tj)+cy*math.sin(tj)-R*A   # >0 이면 아직 안 닿음
def solve(tj):
    a,b=0,math.pi/2
    for _ in range(60):
        c=(a+b)/2
        if gap(c,tj)>0: a=c
        else: b=c
    return a
tc=solve(0); tb=math.atan(A); print('contact deg',math.degrees(tc),math.degrees(math.asin(G)),'balance deg',math.degrees(tb))
rest=.5
for _ in range(200): rest=solve(rest)
print('rest deg',math.degrees(rest))
# 에너지 검사: 가장 손해 보는 조건(완전 비탄성 충돌, 마찰 없음, 앞 도미노의 도움 무시)에서도 연쇄가 이어지는지
I=lambda h:(1+A*A)/3*h**5*A; M=lambda h:A*h**3; yc=lambda h,t:h/2*math.cos(t)+A*h/2*math.sin(t)
k=(solve(1e-5)-solve(0))/1e-5; kk=(solve(tb+1e-5)-solve(tb))/1e-5; Ks=0
for n in range(28):
    w=math.sqrt(2*(Ks+M(1)*(yc(1,tb)-yc(1,tc)))/I(1)); Ie=I(1)*k*k+I(R); wj=I(1)*k*w/Ie; E=.5*Ie*wj*wj; U0=M(1)*yc(1,tc)+M(R)*yc(R,0)
    mn=min(E+U0-M(1)*yc(1,solve(tb*q/800))-M(R)*yc(R,tb*q/800) for q in range(801)); assert mn>0
    K=E+U0-M(1)*yc(1,solve(tb))-M(R)*yc(R,tb); Ks=K*I(R)/(I(1)*kk*kk+I(R))/R**4
print('28 steps all topple; spare energy (m g H units)',mn/M(1))
json.dump(dict(R=R,H1=H1,A=A,G=G,tc=tc,rest=rest),open('data.json','w'))
