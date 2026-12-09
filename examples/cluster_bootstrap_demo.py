"""第 11 章示例：同一物体的多次试验不独立——朴素区间 vs 按物体的聚类 bootstrap（合成数据）。
运行: python cluster_bootstrap_demo.py [物体数 每物体试验数 种子]
只用标准库。
思路：每个物体有自己的“难度”（成功概率），同一物体的试验彼此相关。
朴素做法把 n_obj*m 次试验当成独立，会低估不确定性；聚类 bootstrap 以物体为单位重抽样。
"""
import sys, random
from math import sqrt
from statistics import NormalDist

n_obj = int(sys.argv[1]) if len(sys.argv) > 1 else 8
m = int(sys.argv[2]) if len(sys.argv) > 2 else 10
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 11
rng = random.Random(seed)

def wilson(k, n, z=NormalDist().inv_cdf(0.975)):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

# 合成：物体难度差异大（0.3~0.95），“我们的方法”在每个物体上平均提高约 0.08
base = [rng.uniform(0.3, 0.95) for _ in range(n_obj)]
A = [[rng.random() < p for _ in range(m)] for p in base]                      # 基线
B = [[rng.random() < min(0.99, p + 0.08) for _ in range(m)] for p in base]    # 我们的方法

def rate(X): return sum(map(sum, X)) / (len(X) * m)

# 1) 朴素：把所有试验当独立，对 B 的成功率给 Wilson 区间
kB = sum(map(sum, B)); nB = n_obj * m
lo, hi = wilson(kB, nB)
print(f"对象数 {n_obj}，每对象 {m} 次，共 {nB} 次")
print(f"我们的方法成功率 {kB/nB:.3f}")
print(f"  朴素 Wilson 95% 区间（假设独立）: [{lo:.3f}, {hi:.3f}] 宽度 {hi-lo:.3f}")

# 2) 聚类 bootstrap：重抽样物体（有放回），再汇总成功率
def cluster_ci(stat, B_rep=5000):
    vals = []
    idx_all = range(n_obj)
    for _ in range(B_rep):
        idx = [rng.choice(idx_all) for _ in idx_all]
        vals.append(stat(idx))
    vals.sort()
    return vals[int(0.025 * B_rep)], vals[int(0.975 * B_rep) - 1]

lo2, hi2 = cluster_ci(lambda idx: sum(sum(B[i]) for i in idx) / (n_obj * m))
print(f"  聚类 bootstrap 95% 区间（按物体重抽样）: [{lo2:.3f}, {hi2:.3f}] 宽度 {hi2-lo2:.3f}")

# 3) 配对差异（同一物体上 B-A）的聚类 bootstrap
diff = rate(B) - rate(A)
lo3, hi3 = cluster_ci(lambda idx: sum(sum(B[i]) - sum(A[i]) for i in idx) / (n_obj * m))
print(f"差异 B-A = {diff:+.3f}，聚类 bootstrap 95% 区间: [{lo3:+.3f}, {hi3:+.3f}]")

# 4) 方差分解（单因素 ANOVA 估计的组内相关 ICC）与设计效应
grand = sum(map(sum, B)) / nB
msb = m * sum((sum(x) / m - grand) ** 2 for x in B) / (n_obj - 1)
msw = sum((v - sum(x) / m) ** 2 for x in B for v in x) / (n_obj * (m - 1))
icc = (msb - msw) / (msb + (m - 1) * msw)
print(f"ICC 估计 {icc:.2f}；设计效应 1+(m-1)ICC = {1+(m-1)*max(icc,0):.2f}；有效样本量约 {nB/(1+(m-1)*max(icc,0)):.0f} 次（名义 {nB} 次）")
