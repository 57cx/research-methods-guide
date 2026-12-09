"""第 9 章示例：小样本 + “只报告显著结果” = 效应被系统性夸大（赢家诅咒）。
设定：方法 M 的真实成功率比基线 B 高 10 个百分点（0.70 vs 0.80）。
每次“实验”两组各做 n 次；用精确 Fisher 检验（双侧）判断是否显著；
统计：显著的比例（功效），以及“只看显著实验”时观察到的平均提升。
运行: python winners_curse_sim.py [实验次数=4000] [种子=1]   只用标准库。
"""
import sys, random, math

def fisher_two_sided(a, b, c, d):
    # 2x2 表 [[a,b],[c,d]]：行=方法，列=成功/失败；超几何分布双侧精确 p
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    def p(x):
        return math.comb(c1, x) * math.comb(n - c1, r1 - x) / math.comb(n, r1)
    p0 = p(a); lo, hi = max(0, r1 - (n - c1)), min(r1, c1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= p0 * (1 + 1e-9)))

reps = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
pB, pM = 0.70, 0.80
print(f"真实提升 = {pM - pB:+.2f}（{pB:.2f} → {pM:.2f}），每个设定模拟 {reps} 次实验")
print(f"{'每组 n':>6} {'功效(显著比例)':>14} {'全部实验的平均提升':>18} {'仅显著实验的平均提升':>20}")
for n in (20, 40, 80, 160, 320):
    sig, all_d, sig_d = 0, [], []
    for _ in range(reps):
        kB = sum(rng.random() < pB for _ in range(n)); kM = sum(rng.random() < pM for _ in range(n))
        d = (kM - kB) / n; all_d.append(d)
        if fisher_two_sided(kM, n - kM, kB, n - kB) < 0.05 and d > 0:
            sig += 1; sig_d.append(d)
    mean = lambda xs: sum(xs) / len(xs) if xs else float('nan')
    print(f"{n:>6} {sig / reps:>14.2f} {mean(all_d):>18.3f} {mean(sig_d):>20.3f}")
