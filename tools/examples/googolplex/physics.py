"""구골플렉스 = 10^(10^100): 1 뒤에 0이 구골(10^100)개. 관측 가능한 우주의 원자 약 10^80개(통용 추정),
우주 나이 137.87억 년(Planck 2018). 그레이엄 수 끝자리: 3의 거듭제곱 탑이라 끝자리가 고정된다."""
import json
from fractions import Fraction as F
googol=10**100; assert len(str(googol))==101
uni=googol//10**80; assert uni==10**20
sec=F(13787)*10**6*31557600; frac=sec*10**12/googol; pct=frac*100
s=0; x=pct
while x<1: x*=10; s+=1
lead=int(x); zeros=s-1                                # 0.(zeros개의 0)lead %
print('완료 % = 0.',zeros,'zeros then',float(x))
def phi(n):
    r=n;p=2;x=n
    while p*p<=x:
        if x%p==0:
            while x%p==0:x//=p
            r-=r//p
        p+=1
    return r-r//x if x>1 else r
def tower(m):                                          # 3^3^3^… mod m (오일러 정리)
    if m==1:return 1
    q=phi(m); return pow(3,tower(q)+q,m)
d=tower(10**12)
# 독립 검증: 고정점 x → 3^x mod 10^12 반복
y=3
for _ in range(60): y=pow(3,y,10**12)
assert y==d and str(d).endswith('2464195387')          # 알려진 값(위키백과)과도 일치
print(d)
json.dump(dict(zeros=zeros,lead=lead,tail=str(d)[-10:]),open('data.json','w'))
