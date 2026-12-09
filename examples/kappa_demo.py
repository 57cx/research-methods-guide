"""两位判定人对同一批抓取试验（看视频判成功/失败）的一致性：原始一致率 vs Cohen's kappa。
演示：同样是 60 次里 54 次一致（90%），成功率接近 50% 与接近 90% 时，kappa 差别很大。
用法: python examples/kappa_demo.py
"""

def kappa(a, b, c, d):
    """2x2 表：a=都判成功, b=甲成功乙失败, c=甲失败乙成功, d=都判失败"""
    n = a + b + c + d
    po = (a + d) / n
    p_yes = ((a + b) / n) * ((a + c) / n)
    p_no = ((c + d) / n) * ((b + d) / n)
    pe = p_yes + p_no
    return po, pe, (po - pe) / (1 - pe)

cases = {
    "情形 A：成功率约一半": (27, 3, 3, 27),
    "情形 B：成功率约九成": (51, 3, 3, 3),
    "情形 C：乙总是更宽松": (30, 0, 6, 24),
}
print(f"{'情形':<16}{'一致率':>8}{'机会一致':>10}{'kappa':>8}   甲判成功/乙判成功")
for name, (a, b, c, d) in cases.items():
    po, pe, k = kappa(a, b, c, d)
    print(f"{name:<16}{po:>8.3f}{pe:>10.3f}{k:>8.3f}   {a+b}/60 vs {a+c}/60")
