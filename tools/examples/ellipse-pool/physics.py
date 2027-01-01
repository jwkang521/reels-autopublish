"""타원 당구대: 한 초점에서 친 공은 한 번 튕기고 반드시 다른 초점으로. 초점을 벗어나면 영영 안 들어가는 궤적."""
import json, math
a,b=1.0,.72; c=math.sqrt(a*a-b*b); PR=.045
def hit(x,y,dx,dy):
    A=dx*dx/a/a+dy*dy/b/b; B=2*(x*dx/a/a+y*dy/b/b); C=x*x/a/a+y*y/b/b-1
    t=(-B+math.sqrt(max(0,B*B-4*A*C)))/2/A; return x+t*dx,y+t*dy,t
def refl(x,y,dx,dy):
    nx,ny=x/a/a,y/b/b; l=math.hypot(nx,ny); nx/=l; ny/=l; d=dx*nx+dy*ny; return dx-2*d*nx,dy-2*d*ny
worst=0; L=[]
for i in range(3600):
    th=2*math.pi*i/3600+1e-4; x,y,t=hit(-c,0,math.cos(th),math.sin(th)); dx,dy=refl(x,y,math.cos(th),math.sin(th))
    worst=max(worst,abs((c-x)*dy-(0-y)*dx)); L.append(t+math.hypot(c-x,y)); 
print('c',c,'miss max',worst,'path min/max',min(L),max(L)); assert worst<1e-9 and max(L)-min(L)<1e-9
def dist(x0,y0,x1,y1,px,py):
    vx,vy=x1-x0,y1-y0; s=max(0,min(1,((px-x0)*vx+(py-y0)*vy)/(vx*vx+vy*vy))); return math.hypot(x0+s*vx-px,y0+s*vy-py)
best=None
for off in (.12,.15,.18):
  for deg in range(0,360,1):
    x,y=-c,-off; th=math.radians(deg); dx,dy=math.cos(th),math.sin(th); P=[(x,y)]; m=9
    for k in range(10000 if False else 400):
        X,Y,_=hit(x,y,dx,dy); m=min(m,dist(x,y,X,Y,c,0)); dx,dy=refl(X,Y,dx,dy); x,y=X,Y; P.append((x,y))
    if best is None or m>best[0]: best=(m,off,deg,P)
  print(off,best[:3])
m,off,deg,P=best
# 검산: 10,000번 튕김
x,y=P[0]; th=math.radians(deg); dx,dy=math.cos(th),math.sin(th); mm=9
for k in range(10000):
    X,Y,_=hit(x,y,dx,dy); mm=min(mm,dist(x,y,X,Y,c,0)); dx,dy=refl(X,Y,dx,dy); x,y=X,Y
print('10,000 bounces, closest to pocket centre',mm,'pocket',PR); assert mm>PR*1.5
json.dump(dict(a=a,b=b,c=c,PR=PR,off=off,P=[[round(p,5),round(q,5)] for p,q in P[:161]]),open('data.json','w'))
