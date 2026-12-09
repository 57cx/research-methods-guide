"""第 11 章示例：两个 Wilson 区间重叠，并不代表差异“不显著”。
对两组成功次数，打印各自 Wilson 95% 区间、差值的 Newcombe（混合 Wilson）95% 区间、
Fisher 精确检验双侧 p。只用标准库。
运行: python ci_overlap_demo.py [kA nA kB nB]   默认 95 120 78 120
"""
import sys, math
Z = 1.959963984540054

def wilson(k, n, z=Z):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

def newcombe(kA, nA, kB, nB):
    pA, pB = kA / nA, kB / nB; lA, uA = wilson(kA, nA); lB, uB = wilson(kB, nB); d = pA - pB
    return d - math.sqrt((pA - lA) ** 2 + (uB - pB) ** 2), d + math.sqrt((uA - pA) ** 2 + (pB - lB) ** 2)

def fisher(a, b, c, d):
    r1, c1, n = a + b, a + c, a + b + c + d
    p = lambda x: math.comb(c1, x) * math.comb(n - c1, r1 - x) / math.comb(n, r1)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, r1 - (n - c1)), min(r1, c1) + 1) if p(x) <= p0 * (1 + 1e-9)))

kA, nA, kB, nB = (map(int, sys.argv[1:5]) if len(sys.argv) >= 5 else (95, 120, 78, 120))
lA, uA = wilson(kA, nA); lB, uB = wilson(kB, nB); dl, du = newcombe(kA, nA, kB, nB)
print(f"A: {kA}/{nA} = {kA/nA:.3f}  Wilson95 [{lA:.3f}, {uA:.3f}]")
print(f"B: {kB}/{nB} = {kB/nB:.3f}  Wilson95 [{lB:.3f}, {uB:.3f}]")
print(f"两个区间是否重叠: {'是' if lA <= uB and lB <= uA else '否'}（重叠部分 [{max(lA, lB):.3f}, {min(uA, uB):.3f}]）")
print(f"差值 A-B = {kA/nA - kB/nB:+.3f}  Newcombe95 [{dl:+.3f}, {du:+.3f}]  ->  {'不含 0' if dl > 0 or du < 0 else '含 0'}")
print(f"Fisher 精确检验双侧 p = {fisher(kA, nA - kA, kB, nB - kB):.4f}")
