"""뉴컴의 역설 기댓값: 정확도 p, 상자 A 1,000달러(항상), 상자 B 100만 달러(기계가 'B만'을 예측했을 때만)."""
import json, random
one=lambda p:p*1e6; two=lambda p:(1-p)*1e6+1000
p=.99; assert abs(one(p)-990000)<1e-6 and abs(two(p)-11000)<1e-6
be=(1e6+1000)/2e6; assert abs(one(be)-two(be))<1e-6 and be==.5005
R=random.Random(1); n=400000                                    # 독립 검증: 몬테카를로
a=sum(1e6*(R.random()<p) for _ in range(n))/n; b=sum(1000+1e6*(R.random()>=p) for _ in range(n))/n
print(a,b,be); assert abs(a-990000)<1500 and abs(b-11000)<1500
json.dump(dict(one=one(p),two=two(p),be=be),open('data.json','w'))
