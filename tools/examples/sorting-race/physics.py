"""정렬 경주: 막대 100개, 같은 비교 속도. 버블(조기 종료)·삽입·병합의 실제 비교 횟수를 센다. 화면(scene.html)은 JS로 따로 구현해 횟수가 같은지 확인."""
import json,math,random
random.seed(7); n=100; a=list(range(1,n+1)); random.shuffle(a)
def bubble(a):
    a=a[:];c=0
    for i in range(len(a)-1,0,-1):
        sw=False
        for j in range(i):
            c+=1
            if a[j]>a[j+1]:a[j],a[j+1]=a[j+1],a[j];sw=True
        if not sw:break
    return a,c
def insertion(a):
    a=a[:];c=0
    for i in range(1,len(a)):
        j=i
        while j>0:
            c+=1
            if a[j-1]>a[j]:a[j-1],a[j]=a[j],a[j-1];j-=1
            else:break
    return a,c
def merge(a):
    if len(a)<2:return a[:],0
    m=len(a)//2;l,x=merge(a[:m]);r,y=merge(a[m:]);o=[];c=x+y
    while l and r:
        c+=1;o.append(l.pop(0) if l[0]<=r[0] else r.pop(0))
    return o+l+r,c
R={f.__name__:f(a) for f in(bubble,insertion,merge)}
for o,_ in R.values(): assert o==sorted(a)
cnt={k:v[1] for k,v in R.items()}
inv=sum(a[i]>a[j] for i in range(n) for j in range(i+1,n)); assert inv<=cnt['insertion']<=inv+n-1  # 독립 검증: 전도 수
N=1e9; Y=31557600
big=dict(merge_s=(N*math.log2(N)-N)/1e9,insertion_y=N*N/4/1e9/Y,bubble_y=N*N/2/1e9/Y)
bogo=math.factorial(27)/1e9/Y; assert abs(math.exp(math.lgamma(28))/1e9/Y/bogo-1)<1e-9
print(cnt,inv,big,bogo/1e9,bogo/13.787e9)
# 마지막 문제: 5개를 항상 정렬하는 최소 비교 = 7. 하한 ceil(log2 120)=7, 상한은 병합 삽입을 120가지 순서에 모두 실행
from itertools import permutations
def five(p):
    c=0
    def lt(x,y):
        nonlocal c; c+=1; return x<y
    a,b,d,e,f=p
    if not lt(a,b):a,b=b,a
    if not lt(d,e):d,e=e,d
    if not lt(b,e):a,b,d,e=d,e,a,b          # a<b<e, d<e
    L=[a,b,e]
    i=1 if not lt(f,b) else 0                 # f를 이분 삽입(2회)
    if i: L.insert(2 if lt(f,e) else 3,f)
    else: L.insert(0 if lt(f,a) else 1,f)
    M=L[:L.index(e)]; lo,hi=0,len(M)          # d는 e보다 작은 쪽에만(2회 이하)
    while lo<hi:
        m=(lo+hi)//2
        if lt(d,M[m]):hi=m
        else:lo=m+1
    L.insert(lo,d); return L,c
W=[five(p) for p in permutations(range(5))]
assert all(o==sorted(o) for o,_ in W) and max(c for _,c in W)==7==math.ceil(math.log2(120))
json.dump(dict(a=a,cnt=cnt,big=big,bogo_Gy=bogo/1e9,ages=bogo/13.787e9),open('data.json','w'))
