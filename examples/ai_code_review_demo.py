"""示范：一段“看起来很合理”的统计代码，为什么要写测试去验证它。

场景：真机抓取 10 次成功 9 次，想报告成功率及 95% 区间。
一种常见（AI 也常常给出）的写法是正态近似（Wald）区间；小样本、接近 0 或 1 时很不可靠。
本脚本用几个“你一眼就知道答案”的边界用例，把问题暴露出来。
"""
import math


def wald(k, n, z=1.959964):
    p = k / n
    h = z * math.sqrt(p * (1 - p) / n)
    return p - h, p + h


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def check(name, f):
    print(f"--- {name}")
    for k, n in [(9, 10), (10, 10), (0, 10), (46, 120), (84, 120)]:
        lo, hi = f(k, n)
        flag = ""
        if lo < 0 or hi > 1:
            flag += "  <-- 区间越界(超出[0,1])"
        if hi - lo < 1e-9:
            flag += "  <-- 区间宽度为0(声称完全确定)"
        print(f"{k:>3}/{n:<3}  [{lo:.3f}, {hi:.3f}]{flag}")


if __name__ == "__main__":
    check("Wald（正态近似）", wald)
    check("Wilson", wilson)
