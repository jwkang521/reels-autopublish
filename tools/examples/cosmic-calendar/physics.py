"""우주 137.87억 년(Planck 2018)을 365일로 줄인 달력. 위치 = (1 − t/나이)×365일.
태양 45.67억 년 전, 가장 이른 확실한 생명 흔적 약 35억 년 전, 공룡 약 2억 3,300만 년 전, 멸종 6,600만 년 전, 호모 사피엔스 약 30만 년 전(제벨 이르후드),
대피라미드 약 4,586년 전. 스테고사우루스 약 1억 5,500만~1억 4,500만 년 전, 티라노사우루스 약 6,800만~6,600만 년 전."""
import json,datetime as dt
from fractions import Fraction as F
AGE=13_787_000_000
ev=dict(sun=4_567_000_000,life=3_500_000_000,dino=233_000_000,stego=150_000_000,trex=66_000_000,human=300_000,pyramid=4_586,life80=80)
out={}
base=dt.datetime(2025,1,1)             # 평년
for k,a in ev.items():
    day=(1-a/AGE)*365
    left=a/AGE*365*86400               # 자정까지 남은 초
    exact=F(AGE-a,AGE)*365             # 독립 검증: 정수 분수
    assert abs(float(exact)-day)<1e-9
    d=base+dt.timedelta(days=day); assert d.year==2025
    out[k]=dict(age=a,day=day,left=left,date=d.strftime('%b %-d'),clock=d.strftime('%H:%M:%S'))
    print(f"{k:8s} {out[k]['date']:7s} {out[k]['clock']}  left {left:,.2f}s")
# 반전: 가장 불리한 연대로도 성립하는지
assert 145-68 > 68, 'stego-trex'
print('stego→T.rex 최소',145-68,'M년, T.rex→오늘 최대',68,'M년')
json.dump(out,open('data.json','w'),indent=1)
