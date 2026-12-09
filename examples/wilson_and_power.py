"""成功率的区间估计与样本量估算（配套第 8、9、11 章）。
只依赖标准库；--simulate 需要 numpy 和 scipy（用 Fisher 精确检验模拟功效）。
用法:
  python wilson_and_power.py ci 14 20            # 14/20 的 Wilson 95% 区间
  python wilson_and_power.py n_ci 0.7 0.1        # 期望成功率约 0.7、区间半宽 ≤0.1 需要多少次
  python wilson_and_power.py n_two 0.7 0.85      # 两组成功率 0.7 vs 0.85，每组需要多少次（α=0.05 双侧，功效 0.8，正态近似）
  python wilson_and_power.py simulate 0.7 0.85 50  # 每组 50 次时 Fisher 检验的模拟功效
"""
import sys
from math import sqrt, ceil
from statistics import NormalDist

def wilson(k, n, conf=0.95):
    z = NormalDist().inv_cdf(0.5 + conf / 2)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

def n_for_halfwidth(p, hw, conf=0.95):
    for n in range(2, 100000):
        lo, hi = wilson(round(p * n), n, conf)
        if (hi - lo) / 2 <= hw:
            return n

def n_two_proportions(p1, p2, alpha=0.05, power=0.8):
    N = NormalDist()
    za, zb = N.inv_cdf(1 - alpha / 2), N.inv_cdf(power)
    pb = (p1 + p2) / 2
    return ceil((za * sqrt(2 * pb * (1 - pb)) + zb * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2)

def simulate(p1, p2, n, sims=3000, seed=0):
    import numpy as np
    from scipy.stats import fisher_exact
    rng = np.random.default_rng(seed)
    hit = 0
    for _ in range(sims):
        a, b = rng.binomial(n, p1), rng.binomial(n, p2)
        hit += fisher_exact([[a, n - a], [b, n - b]])[1] < 0.05
    return hit / sims

if __name__ == "__main__":
    cmd, *a = sys.argv[1:]
    if cmd == "ci":
        lo, hi = wilson(int(a[0]), int(a[1])); print(f"{a[0]}/{a[1]} = {int(a[0])/int(a[1]):.3f}, Wilson 95% CI [{lo:.3f}, {hi:.3f}]")
    elif cmd == "n_ci":
        print(n_for_halfwidth(float(a[0]), float(a[1])))
    elif cmd == "n_two":
        print(n_two_proportions(float(a[0]), float(a[1])))
    elif cmd == "simulate":
        print(simulate(float(a[0]), float(a[1]), int(a[2])))
