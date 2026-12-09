"""第 9/11 章示例：时间漂移 + “先测完 A 再测 B” = 凭空出现的差异。
设定：两种方法真实成功率完全相同；但随着试验进行（电量下降、关节发热、标定漂移），
成功率从 0.85 线性降到 0.65。比较三种执行顺序：
  sequential：先做完 B 的 n 次，再做 M 的 n 次；
  alternating：B、M 交替；
  randomized：每对内随机先后（配对随机化）。
统计每种顺序下观察到的平均差异 (M-B) 与“Fisher p<0.05”的比例（真实差异为 0，理想值约 0.05 以下）。
运行: python drift_confound_sim.py [每种方法次数=100] [重复=2000] [种子=2]   只用标准库。
"""
import sys, random, math

def fisher(a, b, c, d):
    r1, c1, n = a + b, a + c, a + b + c + d
    p = lambda x: math.comb(c1, x) * math.comb(n - c1, r1 - x) / math.comb(n, r1)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, r1 - (n - c1)), min(r1, c1) + 1) if p(x) <= p0 * (1 + 1e-9)))

n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
reps = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 2)
T = 2 * n
prob = lambda t: 0.85 - 0.20 * t / (T - 1)      # 第 t 次试验（0 起）的成功率，与方法无关

def order(kind):
    if kind == "sequential": return ["B"] * n + ["M"] * n
    if kind == "alternating": return ["B", "M"] * n
    seq = []
    for _ in range(n):
        pair = ["B", "M"]; rng.shuffle(pair); seq += pair
    return seq

print(f"真实差异 = 0；成功率随序号从 0.85 降到 0.65；每种方法 {n} 次，重复 {reps} 次")
print(f"{'执行顺序':<12} {'平均观察差异 M-B':>16} {'p<0.05 的比例':>14}")
for kind in ("sequential", "alternating", "randomized"):
    ds, sig = [], 0
    for _ in range(reps):
        k = {"B": 0, "M": 0}
        for t, m in enumerate(order(kind)):
            k[m] += rng.random() < prob(t)
        ds.append((k["M"] - k["B"]) / n)
        sig += fisher(k["M"], n - k["M"], k["B"], n - k["B"]) < 0.05
    print(f"{kind:<12} {sum(ds)/reps:>+16.3f} {sig/reps:>14.3f}")
