"""52! 카드 순서: 정확한 정수 계산 + 독립 검증. 비교 수치 출처:
 - 지금까지 태어난 사람 ≈ 1,170억 명 (Population Reference Bureau, 2022 추정)
 - 우주 나이 137.87억 년 (Planck 2018)"""
import math, json, random
from fractions import Fraction
N = math.factorial(52)
# 독립 검증 1: 곱을 직접
p = 1
for k in range(52, 0, -1): p *= k
assert p == N
# 독립 검증 2: lgamma
assert abs(math.lgamma(53) / math.log(10) - math.log10(N)) < 1e-9
digits = str(N); assert len(digits) == 68
humans = 117e9
secs = 13.787e9 * 365.25 * 86400
k = humans * secs                       # 셔플 횟수
frac = k / N                            # 지금까지 나온 순서 비율(최대)
# 생일 문제 근사: P(겹침) = 1 - exp(-k(k-1)/(2N)), k^2/N 이 매우 작아 ≈ k^2/(2N)
pc = -math.expm1(-k * (k - 1) / (2 * N))
partial = []; acc = 1
for i in range(52):
    acc *= (52 - i); partial.append(str(acc))
rnd = random.Random(52); order = list(range(52)); rnd.shuffle(order)
d = dict(fact=digits, sci="8.07 × 10⁶⁷", partial=partial, shuffles=k, secs=secs, frac=frac,
         p_collision=pc, one_in=round(1 / pc), order=order)
json.dump(d, open("data.json", "w"))
print("52! =", digits, "\nsci %.4e" % N, "\nshuffles %.3e" % k, "secs %.4e" % secs,
      "\nfraction %.3e" % frac, "-> percent %.3e" % (frac * 100), "\nP(any repeat) %.3e = 1 in %.3e" % (pc, 1 / pc))
