"""카프리카 상수 6174: 네 자리 숫자(모두 같은 숫자 제외)를 큰 순서−작은 순서로 반복하면 항상 6174, 최대 7단계. 전수 검사."""
import json
def st(n): s=sorted(f'{n:04d}'); return int(''.join(s[::-1]))-int(''.join(s))
def st2(n):                                              # 독립 계산: 자릿수 식 999(a-d)+90(b-c)
    d=[]; m=n
    for _ in range(4): d.append(m%10); m//=10
    d.sort(reverse=True); return 999*(d[0]-d[3])+90*(d[1]-d[2])
steps=[]
for n in range(10000):
    assert st(n)==st2(n)
    if n%1111==0: steps.append(-1); continue
    k=0;m=n
    while m!=6174: m=st(m);k+=1; assert k<=7
    steps.append(k)
assert sum(s>=0 for s in steps)==9990 and max(steps)==7 and st(6174)==6174
path=[2027]
while path[-1]!=6174: path.append(st(path[-1]))
assert path==[2027,6993,6264,4176,6174]
fix=[n for n in range(1,10000) if st(n)==n]; assert fix==[6174]
def s5(n): s=sorted(f'{n:05d}'); return int(''.join(s[::-1]))-int(''.join(s))
assert not [n for n in range(1,100000) if s5(n)==n]          # 다섯 자리는 멈추는 수가 없다(전수)
cyc=[61974]
while s5(cyc[-1])!=61974: cyc.append(s5(cyc[-1]))
assert cyc==[61974,82962,75933,63954]
json.dump(dict(cyc=cyc,steps=steps,path=path),open('data.json','w'))
print(path,[steps.count(k) for k in range(8)])
