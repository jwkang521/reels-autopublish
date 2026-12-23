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
json.dump(dict(a=a,cnt=cnt,big=big,bogo_Gy=bogo/1e9,ages=bogo/13.787e9),open('data.json','w'))
