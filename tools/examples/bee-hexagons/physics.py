"""같은 넓이 방, 같은 양의 밀랍. 벽은 이웃과 공유. 삼각형·사각형·육각형이 몇 칸까지 짓는지."""
import json, math
def tri():
    s=math.sqrt(4/math.sqrt(3)); h=s*math.sqrt(3)/2; C=[]
    for j in range(3):
        for i in range(80):
            x=i*s/2; up=(i+j)%2==0; y=j*h
            C.append([(x,y+h),(x+s,y+h),(x+s/2,y)] if up else [(x,y),(x+s,y),(x+s/2,y+h)])
    return C
def sq(): return [[(i,j),(i+1,j),(i+1,j+1),(i,j+1)] for i in range(40) for j in range(4)]
def hx():
    a=math.sqrt(2/(3*math.sqrt(3))); w=a*math.sqrt(3); C=[]
    for j in range(4):
        for i in range(40):
            cx=(i+.5+(j%2)*.5)*w; cy=a+1.5*a*j; C.append([(cx+a*math.sin(math.pi/3*k),cy-a*math.cos(math.pi/3*k)) for k in range(6)])
    return C
def area(p): return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
W=122; out={}
for n,C in (('tri',tri()),('sq',sq()),('hex',hx())):
    assert all(abs(area(p)-1)<1e-9 for p in C); C.sort(key=lambda p:(round(sum(q[0] for q in p)/len(p),6),p[0][1])); seen=set(); use=0; L=[]
    for p in C:
        E=[];c=0
        for i in range(len(p)):
            a,b=p[i],p[(i+1)%len(p)]; k=tuple(sorted([(round(a[0],4),round(a[1],4)),(round(b[0],4),round(b[1],4))]))
            if k not in seen: E.append([*k[0],*k[1]]); c+=math.dist(a,b)
        if use+c>W: break
        for e in E: seen.add(((e[0],e[1]),(e[2],e[3])))
        use+=c; L.append(dict(p=[[round(q[0],4),round(q[1],4)] for q in p],e=E,w=round(use,4)))
    print(n,len(L),'cells, wax',use,'reach',max(q[0] for c in L for q in c['p'])); out[n]=L
# 무한히 깔았을 때 방 하나당 벽 길이(공유 반영) = 둘레/2
P={'tri':3*math.sqrt(4/math.sqrt(3))/2,'sq':2.0,'hex':3*math.sqrt(2/(3*math.sqrt(3)))}
print(P,'hex vs tri',1-P['hex']/P['tri'],'hex vs sq',1-P['hex']/P['sq'],'Hales 12^(1/4)=',12**.25)
json.dump(out,open('data.json','w'))
