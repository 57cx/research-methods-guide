"""统计速查：只用标准库的几个常用函数（配套附录 F）。每个函数在 __main__ 里有一个可手算核对的自检。
运行: python stats_cheatsheet.py
"""
import math, random
from statistics import NormalDist

def wilson(k, n, conf=0.95):
    """二项比例的 Wilson 区间。"""
    z = NormalDist().inv_cdf(0.5 + conf / 2); p = k / n
    d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

def mcnemar_exact(b, c):
    """配对二分类：b = A成功B失败 的对数，c = A失败B成功 的对数。精确（二项）双侧 p 值。"""
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    p = 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)

def paired_bootstrap_ci(diffs, reps=10000, conf=0.95, seed=0):
    """成对差异（每个配对一个数）的均值的百分位 bootstrap 区间。"""
    rng = random.Random(seed); n = len(diffs)
    ms = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(reps))
    a = (1 - conf) / 2
    return ms[int(a * reps)], ms[int((1 - a) * reps) - 1]

def paired_permutation_p(diffs, reps=20000, seed=0):
    """成对差异的符号翻转置换检验（双侧）。"""
    rng = random.Random(seed); n = len(diffs); obs = abs(sum(diffs))
    hit = sum(abs(sum(d if rng.random() < 0.5 else -d for d in diffs)) >= obs for _ in range(reps))
    return (hit + 1) / (reps + 1)

def holm(pvals):
    """Holm 校正后的 p 值（保持输入顺序）。"""
    m = len(pvals); order = sorted(range(m), key=lambda i: pvals[i]); adj = [0.0] * m; run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * pvals[i])); adj[i] = run
    return adj

def n_per_group_two_props(p1, p2, alpha=0.05, power=0.8):
    """两独立比例比较（正态近似、双侧）每组所需样本量。"""
    za = NormalDist().inv_cdf(1 - alpha / 2); zb = NormalDist().inv_cdf(power)
    return math.ceil((za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2)

if __name__ == "__main__":
    lo, hi = wilson(39, 60); print(f"wilson(39,60) = [{lo:.3f}, {hi:.3f}]   # 独立手算 [0.524, 0.758]")
    print(f"mcnemar_exact(8,2) = {mcnemar_exact(8, 2):.6f}   # 2*(1+10+45)/1024 = 0.109375")
    print("holm([0.004,0.03,0.2,0.04]) =", [round(x, 3) for x in holm([0.004, 0.03, 0.2, 0.04])], "  # 0.016, 0.09, 0.2, 0.09")
    print("n_per_group_two_props(0.35,0.65) =", n_per_group_two_props(0.35, 0.65), "  # 约 40（正态近似）")
    d = [1] * 12 + [0] * 40 + [-1] * 8     # 60 对：B 赢 12，平 40，A 赢 8（合成）
    print("paired diff mean = %.3f" % (sum(d) / len(d)), " bootstrap CI =", tuple(round(x, 3) for x in paired_bootstrap_ci(d)),
          " permutation p = %.3f" % paired_permutation_p(d))
