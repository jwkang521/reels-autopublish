"""관측 가능한 우주(지름 약 930억 광년 = 8.8e26 m)를 반씩 자를 때 각 크기에 닿는 자르기 횟수.
n번 자른 뒤 길이 = L0 / 2^n. 크기 s 이하가 되는 첫 n = ceil(log2(L0/s)).
기준값: 은하수 원반 ~10만 광년, 해왕성 궤도 지름 2×30.07 AU, 지구 지름 12,742 km, 사람 1.7 m, 머리카락 굵기 ~70 µm(17~180 µm),
바이러스 ~100 nm, 수소 원자 지름 ~1.06e-10 m(보어 반지름×2), 양성자 지름 2×0.841 fm, 플랑크 길이 1.616255e-35 m(CODATA 2018)."""
import json, math
from fractions import Fraction
LY=9.4607304725808e15; AU=1.495978707e11
L0=8.8e26
M=[("the Milky Way",1e5*LY),("our Solar System",2*30.07*AU),("Earth",1.2742e7),("you",1.7),("a human hair",7e-5),
   ("a virus",1e-7),("an atom",1.06e-10),("a proton",2*0.841e-15),("the Planck length",1.616255e-35)]
out=[]
for name,s in M:
    n=math.ceil(math.log2(L0/s))
    # 독립 검증: 정수 2의 거듭제곱과 유리수 비교(부동소수 없이)
    q=Fraction(L0)/Fraction(s); assert 2**(n-1) < q <= 2**n
    out.append(dict(name=name,size=s,cut=n,len_after=L0/2**n))
half=out[-1]['cut']/2
mid=L0/2**103
for o in out: print(f"{o['name']:20s} size {o['size']:.3e}  cut {o['cut']:3d}  length after {o['len_after']:.3e}")
print('total',out[-1]['cut'],'half 103 ->',mid,'m')
json.dump(dict(L0=L0,M=out,total=out[-1]['cut'],mid=mid),open('data.json','w'),indent=1)
