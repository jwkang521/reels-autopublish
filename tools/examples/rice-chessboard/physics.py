"""체스판 쌀알: 1칸 1알, 칸마다 2배. 쌀 1알 약 25 mg(천립중 19~27 g, PMC5223260), 겉보기 밀도 약 0.8 t/m³,
안식각 약 31°(같은 논문 28.5~36.2°). 세계 쌀 생산 545.7백만 t(2025/26, 도정 기준, USDA ERS Rice Outlook RCS-26I). 킬리만자로 5,895 m."""
import json,math
G=25e-6 # kg
last=2**63; before=sum(2**k for k in range(63)); total=last+before
assert total==2**64-1 and last-before==1          # 직접 합산 vs 닫힌 식
# 독립 검증: 한 칸씩 두 배(반복 덧셈)
g=1; acc=0
for k in range(64): acc+=g; g+=g
assert acc==total
rows=[(2**(8*r)-1)*G for r in range(1,9)]          # 행별 누적 무게 kg
tot_t=total*G/1000; yrs=tot_t/545.7e6
V=tot_t/0.8/1e9; th=math.radians(31); h=(3*V*math.tan(th)**2/math.pi)**(1/3); r=h/math.tan(th)
assert abs(math.pi*r*r*h/3-V)/V<1e-9
print('total t',tot_t,'years',yrs,'V km3',V,'h',h,'r',r,'rows kg',rows)
assert 700<total*23e-9/545.7e6<yrs<900              # 알 무게 23 mg로도 '약 800년'
json.dump(dict(last=str(last),before=str(before),total_Gt=tot_t/1e9,years=yrs,h_km=h,r_km=r,rows_kg=rows),open('data.json','w'),indent=1)
