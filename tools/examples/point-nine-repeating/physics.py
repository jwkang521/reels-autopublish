"""0.999… = 1 : 화면에 쓰는 값을 정확한 분수(Fraction)로 계산·검증한다."""
from fractions import Fraction as F
import json
N = 12
rows = []
for n in range(1, N + 1):
    v = sum(F(9, 10**k) for k in range(1, n + 1))          # 0.99…9 (n개)
    gap = 1 - v
    assert gap == F(1, 10**n)                                # 간격은 정확히 10^-n
    rows.append(dict(n=n, value="0." + "9" * n, gap="0." + "0" * (n - 1) + "1"))
# 무한히 이어지면: 모든 n에 대해 0 ≤ gap < 10^-n 인 수는 0 뿐 (아르키메데스 성질)
# 기하급수 합: Σ 9/10^k = 9/10 / (1 - 1/10) = 1
assert F(9, 10) / (1 - F(1, 10)) == 1
# 1/3 = 0.333… : 긴 나눗셈 자릿수가 모두 3, 3배 하면 모든 자리 9
digits, r = [], 1
for _ in range(30):
    r *= 10; digits.append(r // 3); r %= 3
assert set(digits) == {3} and r == 1
assert 3 * F(1, 3) == 1
json.dump(dict(rows=rows), open("data.json", "w"))
print("ok: gap(n)=10^-n for n=1..%d, Σ9/10^k=1, 1/3 digits all 3, 3×(1/3)=1" % N)
