"""콘웨이의 생명 게임. R-펜토미노(점 5개)가 1,103세대 뒤 안정되는지, 고스퍼 글라이더 총이 30세대마다 하나씩 쏘는지, 두 글라이더 흐름의 상쇄(논리 게이트)를 직접 돌려 확인."""
import json, numpy as np
from collections import Counter
def step(S):
    c=Counter((x+i,y+j) for x,y in S for i in(-1,0,1) for j in(-1,0,1) if i or j); return {p for p,n in c.items() if n==3 or(n==2 and p in S)}
R={(1,0),(2,0),(0,1),(1,1),(1,2)}; S=set(R); G=[S]
for i in range(1400): S=step(S);G.append(S)
pop=[len(s) for s in G]
# 안정 = 글라이더(이동)와 주기 2 진동자만 남음. 세대 n 이후 개체 수가 116으로 일정한 첫 n
last=max(i for i in range(1400) if pop[i]!=116)+1; print('settles at',last,'pop',pop[last],'max pop',max(pop)); assert last==1103 and pop[1103]==116
near=lambda s:{p for p in s if -45<p[0]<55 and -50<p[1]<50}
assert near(G[1103]&G[1105])==near(G[1105]&G[1107])
# 독립 검증: 넘파이 격자(1,103세대 동안 글라이더가 닿지 않는 크기)
n=1000;A=np.zeros((n,n),np.uint8)
for x,y in R:A[y+500,x+500]=1
for i in range(1103):
    c=sum(np.roll(np.roll(A,a,0),b,1) for a in(-1,0,1) for b in(-1,0,1) if a or b);A=((c==3)|((c==2)&(A==1))).astype(np.uint8)
assert {(x-500,y-500) for y,x in zip(*np.nonzero(A))}==G[1103]
gun="""........................O
......................O.O
............OO......OO............OO
...........O...O....OO............OO
OO........O.....O...OO
OO........O...O.OO....O.O
..........O.....O.......O
...........O...O
............OO""".split('\n')
gs={(x,y) for y,l in enumerate(gun) for x,c in enumerate(l) if c=='O'}; S=set(gs);P=[]
for i in range(601):P.append(len(S));S=step(S)
print('gun pop every 30',P[300:601:30]);assert all(P[i+30]-P[i]==5 for i in range(300,570,30))
# 글라이더 총 두 대를 마주 보게(좌우 거울) 놓고 흐름이 서로를 없애는 간격 찾기
def run(dx,dy,ph,T=900):
    B=set(gs)
    for i in range(ph):B=step(B)
    S=set(gs)|{(dx-x,y+dy) for x,y in B};o=[]
    for i in range(T):o.append(S);S=step(S)
    return o
best=None
for dx in range(84,100):
    for ph in range(0,30,1):
        o=run(dx,0,ph,700);p=[len(s) for s in o]
        if max(y for s in (o[660],o[690]) for _,y in s)<60 and p[690]==p[660]==p[630]: best=(dx,ph);break
    if best:break
print('annihilating guns',best)
w=lambda s,b:sorted([x,y] for x,y in s if b[0]<=x<b[1] and b[2]<=y<b[3])
B=(-62,66,-90,90)
pk=lambda s:''.join('%03d%03d'%(x+100,y+100) for x,y in w(s,B))
o=run(best[0],0,best[1],700)
gu=run(4000,0,0,700) if 0 else None
json.dump(dict(R=[pk(s) for s in G[:1112]],pop=pop[:1112],gate=[pk(s) for s in [{(x-best[0]//2,y) for x,y in s} for s in o[:560]]],gun=[pk({(x-30,y) for x,y in s}) for s in (lambda q:q)([*(lambda a:[a.append(step(a[-1])) or a[-2] for _ in range(420)])([set(gs)])])],best=best),open('data.json','w'))
