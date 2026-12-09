"""配对成功/失败数据的分析演示（配套第 11 章）。数据是**合成**的，仅用于演示方法。
内容：Wilson 区间、McNemar 精确检验（配对）、配对自助法（bootstrap）估计成功率差的区间、Holm 多重比较校正。
仅依赖标准库。运行: python paired_analysis_demo.py
"""
import random
from math import comb, sqrt
from statistics import NormalDist

def wilson(k, n, conf=0.95):
    z = NormalDist().inv_cdf(0.5 + conf / 2); p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

def mcnemar_exact(b, c):
    """b: A 成功 B 失败 的对数; c: A 失败 B 成功 的对数。双侧精确二项检验 (p=0.5)。"""
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    p = 2 * sum(comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, p)

def paired_bootstrap_diff(pairs, B=10000, seed=0, conf=0.95):
    rng = random.Random(seed); n = len(pairs); diffs = []
    for _ in range(B):
        s = [pairs[rng.randrange(n)] for _ in range(n)]
        diffs.append(sum(a for a, _ in s) / n - sum(b for _, b in s) / n)
    diffs.sort(); lo = diffs[int((1 - conf) / 2 * B)]; hi = diffs[int((1 + conf) / 2 * B) - 1]
    return lo, hi

def holm(pvals, alpha=0.05):
    m = len(pvals); order = sorted(range(m), key=lambda i: pvals[i]); out = [False] * m
    for rank, i in enumerate(order):
        if pvals[i] <= alpha / (m - rank): out[i] = True
        else: break
    return out

if __name__ == "__main__":
    rng = random.Random(1)
    # 合成：同一批 60 个初始条件上，方法 A（真实成功率 0.85）与基线 B（0.70）各做一次；
    # 两者的成功有一定相关（容易的初始条件两者都容易成功）。
    pairs = []
    for _ in range(60):
        easy = rng.random()
        a = rng.random() < (0.85 + (easy - 0.5) * 0.2)
        b = rng.random() < (0.70 + (easy - 0.5) * 0.3)
        pairs.append((int(a), int(b)))
    ka, kb = sum(a for a, _ in pairs), sum(b for _, b in pairs); n = len(pairs)
    print(f"A: {ka}/{n}  Wilson95 = {tuple(round(x,3) for x in wilson(ka,n))}")
    print(f"B: {kb}/{n}  Wilson95 = {tuple(round(x,3) for x in wilson(kb,n))}")
    b_ = sum(1 for a, b in pairs if a and not b); c_ = sum(1 for a, b in pairs if (not a) and b)
    print(f"不一致对：A成B败={b_}, A败B成={c_}; McNemar 精确 p = {mcnemar_exact(b_, c_):.4f}")
    lo, hi = paired_bootstrap_diff(pairs)
    print(f"成功率差 (A-B) = {ka/n - kb/n:+.3f}, 配对 bootstrap 95% 区间 = [{lo:+.3f}, {hi:+.3f}]")
    ps = [0.004, 0.03, 0.2, 0.04]
    print("Holm 校正(α=0.05):", dict(zip(ps, holm(ps))))
