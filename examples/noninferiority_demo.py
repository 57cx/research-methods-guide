"""第 11 章示例：想说“新方法在容易条件下没有变差”时，用非劣效思路而不是“p > 0.05”。
做法：事先定一个可接受的最大下降 margin（这里 10 个百分点），
计算差值（新 - 旧）的 Newcombe 95% 区间；区间下限 > -margin 才能说“没有变差超过 margin”。
只用标准库。运行: python examples/noninferiority_demo.py
"""
import math
Z = 1.959963984540054
MARGIN = 0.10  # 事先设定：下降不超过 10 个百分点可以接受（示例值，需按你的研究目标设定）

def wilson(k, n, z=Z):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

def newcombe(kA, nA, kB, nB):
    pA, pB = kA / nA, kB / nB; lA, uA = wilson(kA, nA); lB, uB = wilson(kB, nB); d = pA - pB
    return d - math.sqrt((pA - lA) ** 2 + (uB - pB) ** 2), d + math.sqrt((uA - pA) ** 2 + (pB - lB) ** 2)

cases = [  # (说明, 新方法成功, 新方法次数, 基线成功, 基线次数)
    ("L1，60 次，几乎相同", 58, 60, 57, 60),
    ("L1，60 次，新方法少 2 次", 55, 60, 57, 60),
    ("L1，20 次，新方法少 1 次", 18, 20, 19, 20),
    ("L1，150 次，新方法少 5 次", 137, 150, 142, 150),
    ("L1，60 次，新方法少 7 次", 50, 60, 57, 60),
]
print(f"margin = -{MARGIN:.2f}")
for name, kA, nA, kB, nB in cases:
    lo, hi = newcombe(kA, nA, kB, nB)
    d = kA / nA - kB / nB
    if lo > -MARGIN:
        verdict = "非劣：可以说没有变差超过 margin"
    elif hi < -MARGIN:
        verdict = "变差超过了 margin"
    elif hi < 0:
        verdict = "确有下降，但是否超过 margin 无法确定"
    else:
        verdict = "不能下结论：区间跨过了 -margin 和 0"
    print(f"{name:<22} {kA}/{nA} vs {kB}/{nB}  差值 {d:+.3f}  95%CI [{lo:+.3f}, {hi:+.3f}]  -> {verdict}")
