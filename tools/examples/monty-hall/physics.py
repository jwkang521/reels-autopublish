"""몬티 홀: (1) 정확한 경우의 수 열거 (2) 1,000판 시뮬레이션(시드 고정) (3) 100문 버전."""
import json, random
from fractions import Fraction as F
# (1) 열거: 차 위치 3 × 내 선택 3, 사회자는 남은 염소 문 중 균등
stay = switch = F(0)
for car in range(3):
    for pick in range(3):
        w = F(1, 9)
        goats = [d for d in range(3) if d != pick and d != car]
        for h in goats:
            other = [d for d in range(3) if d not in (pick, h)][0]
            stay += w / len(goats) * (pick == car); switch += w / len(goats) * (other == car)
assert stay == F(1, 3) and switch == F(2, 3)
# (2) 시뮬레이션
R = random.Random(2026); games = []
for _ in range(1000):
    car, pick = R.randrange(3), R.randrange(3)
    h = R.choice([d for d in range(3) if d != pick and d != car])
    other = 3 - pick - h
    games.append([car, pick, h, int(pick == car), int(other == car)])
s = sum(g[3] for g in games); w = sum(g[4] for g in games)
assert s + w == 1000
# (3) 100문: 내 선택 0, 차는 시드로, 사회자는 차가 아닌 98개를 연다
car100 = R.randrange(1, 100)        # 이 판은 차가 다른 문(확률 99/100인 경우)
order = [d for d in range(1, 100) if d != car100]; R.shuffle(order)
json.dump(dict(games=games, stay=s, switch=w, car100=car100, open100=order), open("data.json", "w"))
print("exact stay", stay, "switch", switch, "| sim stay", s, "switch", w, "| 100-door car", car100)
