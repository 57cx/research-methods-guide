"""AI 生成的绘图代码里最常见的误差线错误之一：对 0/1 成功结果直接用 np.std 当误差线。
本脚本比较三种“误差线”：样本标准差、标准误、Wilson 95% 置信区间。
用法: python examples/success_rate_errorbar_demo.py
"""
import math

def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

cases = [("本方法 L3", 39, 60), ("基线 L3", 21, 60), ("本方法 L1", 58, 60), ("小样本", 9, 10)]
print(f"{'条件':<10}{'k/n':>8}{'p':>7}{'±SD':>16}{'±SE':>16}{'Wilson 95%':>20}")
for name, k, n in cases:
    p = k / n
    sd = math.sqrt(p * (1 - p) * n / (n - 1))  # 0/1 数据的样本标准差（ddof=1）
    se = math.sqrt(p * (1 - p) / n)
    lo, hi = wilson(k, n)
    print(f"{name:<10}{k:>4}/{n:<3}{p:>7.3f}  [{p-sd:+.3f},{p+sd:+.3f}]  [{p-se:+.3f},{p+se:+.3f}]  [{lo:.3f},{hi:.3f}]")
