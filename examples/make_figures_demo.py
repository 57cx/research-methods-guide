"""第 12 章示例：同一份（合成）数据的“坏图”与“好图”。
运行: python make_figures_demo.py [输出目录]   需要 matplotlib
图内用英文标签，避免服务器缺少中文字体；在你的论文里请按目标期刊要求设置字体。
"""
import sys, os, random
from math import sqrt
from statistics import NormalDist
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = sys.argv[1] if len(sys.argv) > 1 else "."
OKABE_ITO = {"orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73", "blue": "#0072B2", "verm": "#D55E00"}

def wilson(k, n, z=NormalDist().inv_cdf(0.975)):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

# 合成数据：3 个扰动水平 × 2 方法，每格 6 个物体 × 10 次试验
rng = random.Random(3)
levels = ["L0", "L1", "L2", "L3"]
true = {"Baseline": [0.90, 0.75, 0.55, 0.35], "Ours": [0.92, 0.88, 0.80, 0.65]}
data = {m: {l: [sum(rng.random() < min(0.98, max(0.05, p + rng.uniform(-0.15, 0.15))) for _ in range(10)) for _ in range(6)]
            for l, p in zip(levels, ps)} for m, ps in true.items()}

# ---------- 坏图：截断纵轴、无区间、无原始点、彩虹式配色 ----------
fig, ax = plt.subplots(figsize=(5, 3.2))
w = 0.35
for j, (m, c) in enumerate([("Baseline", "red"), ("Ours", "green")]):
    ys = [sum(data[m][l]) / 60 * 100 for l in levels]
    ax.bar([i + (j - 0.5) * w for i in range(4)], ys, w, color=c, label=m)
ax.set_ylim(40, 100); ax.set_xticks(range(4)); ax.set_xticklabels(levels); ax.legend()
ax.set_title("Success rate (BAD: truncated axis, no CI, red/green)")
fig.tight_layout(); fig.savefig(os.path.join(out, "ch12_bad.png"), dpi=160); plt.close(fig)

# ---------- 好图：0–100% 轴、Wilson 区间、每个物体的原始点、色盲友好 + 不同标记 ----------
fig, ax = plt.subplots(figsize=(5, 3.2))
styles = {"Baseline": (OKABE_ITO["orange"], "s"), "Ours": (OKABE_ITO["blue"], "o")}
for j, m in enumerate(["Baseline", "Ours"]):
    col, mk = styles[m]
    for i, l in enumerate(levels):
        ks = data[m][l]; k, n = sum(ks), 60
        x = i + (j - 0.5) * 0.28
        for kk in ks:  # 每个物体的 k/10
            ax.scatter(x + rng.uniform(-0.05, 0.05), kk / 10 * 100, s=8, color=col, alpha=0.35, marker=mk, linewidths=0)
        lo, hi = wilson(k, n)
        ax.errorbar(x, k / n * 100, yerr=[[k / n * 100 - lo * 100], [hi * 100 - k / n * 100]], fmt=mk, color=col, ms=6, capsize=3, label=m if i == 0 else None)
ax.set_ylim(0, 105); ax.set_xticks(range(4)); ax.set_xticklabels(levels)
ax.set_xlabel("Disturbance level"); ax.set_ylabel("Success rate (%)"); ax.legend(frameon=False, loc="lower left")
ax.set_title("GOOD: pooled k/60 with Wilson 95% CI + per-object points", fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(out, "ch12_good.png"), dpi=160); plt.close(fig)
print("saved to", out)
