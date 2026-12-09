"""第 12 章示例二：机器人论文里另外三种常见图（全部为合成数据）。
  图 A  失败模式堆叠条（带每类计数）
  图 B  消融：相对完整方法的成对差异 + bootstrap 95% 区间（森林图）
  图 C  多次运行的误差-时间曲线：中位数 + 四分位带 + 每条原始曲线（淡色）
运行: python robot_figures_demo.py [输出目录]   需要 numpy、matplotlib
图内用英文标签，避免服务器缺少中文字体。数据由固定随机种子生成，不代表任何真实实验。
"""
import sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = sys.argv[1] if len(sys.argv) > 1 else "."
C = {"orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73", "blue": "#0072B2", "verm": "#D55E00", "pink": "#CC79A7", "grey": "#999999"}
rng = np.random.default_rng(7)

# ---------- 图 A：失败模式 ----------
modes = ["Perception\n(pose error)", "Planning\n(no IK sol.)", "Contact\n(slip)", "Timeout", "Other"]
counts = {"Baseline": [22, 6, 17, 5, 3], "Ours": [9, 5, 8, 3, 2]}
totals = {"Baseline": 120, "Ours": 120}   # 每方法总试验次数
fig, ax = plt.subplots(figsize=(5.2, 3.2))
cols = [C["blue"], C["orange"], C["green"], C["pink"], C["grey"]]
for i, m in enumerate(["Baseline", "Ours"]):
    left = 0
    for c, k, col in zip(modes, counts[m], cols):
        ax.barh(i, k, left=left, color=col, edgecolor="white", label=c if i == 0 else None)
        ax.text(left + k / 2, i, str(k), ha="center", va="center", fontsize=8, color="white" if col != C["grey"] else "black")
        left += k
    ax.text(left + 1, i, f"{left} fails / {totals[m]} trials", va="center", fontsize=8)
ax.set_yticks([0, 1]); ax.set_yticklabels(["Baseline", "Ours"]); ax.set_xlim(0, 75)
ax.set_xlabel("Number of failed trials"); ax.legend(fontsize=6.5, ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.22))
ax.set_title("Failure modes (counts, same 120 trials per method)", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(out, "ch12_failures.png"), dpi=160); plt.close(fig)

# ---------- 图 B：消融森林图（成对差异 + bootstrap） ----------
n = 80                                   # 80 个配对场景
full = rng.random(n) < 0.82              # 完整方法在每个场景上是否成功
variants = {"w/o depth refinement": 0.70, "w/o grasp-quality filter": 0.76, "w/o contact feedback": 0.60, "w/o re-grasp": 0.79}
fig, ax = plt.subplots(figsize=(5.2, 3.0))
for i, (name, p) in enumerate(variants.items()):
    # 与完整方法相关的变体：以一定概率沿用完整方法的结果
    v = np.where(rng.random(n) < 0.6, full, rng.random(n) < p)
    d = v.astype(float) - full.astype(float)     # 成对差异 ∈ {-1, 0, 1}
    boots = [rng.choice(d, n).mean() * 100 for _ in range(5000)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    m = d.mean() * 100
    ax.errorbar(m, i, xerr=[[m - lo], [hi - m]], fmt="o", color=C["blue"], capsize=3)
    ax.text(hi + 1.5, i, f"{m:+.1f} [{lo:+.1f}, {hi:+.1f}]", va="center", fontsize=7)
ax.axvline(0, color="black", lw=0.8, ls="--")
ax.set_yticks(range(len(variants))); ax.set_yticklabels(list(variants)); ax.invert_yaxis()
ax.set_xlim(-45, 35); ax.set_xlabel("Success-rate change vs. full method (pct. points)")
ax.set_title(f"Ablation: paired bootstrap 95% CI (n={n} paired scenes)", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(out, "ch12_ablation.png"), dpi=160); plt.close(fig)

# ---------- 图 C：多次运行的误差-时间曲线 ----------
t = np.linspace(0, 10, 200)
def runs(decay, noise, k=12):
    base = 8 * np.exp(-decay * t) + 0.5
    return np.array([base * (1 + rng.normal(0, 0.15)) + np.cumsum(rng.normal(0, noise, t.size)) * 0.05 for _ in range(k)]).clip(0)
fig, ax = plt.subplots(figsize=(5.2, 3.2))
for name, (dec, nz), col in [("Baseline", (0.35, 0.6), C["orange"]), ("Ours", (0.7, 0.4), C["blue"])]:
    R = runs(dec, nz)
    for r in R:
        ax.plot(t, r, color=col, alpha=0.15, lw=0.8)
    q1, med, q3 = np.percentile(R, [25, 50, 75], axis=0)
    ax.fill_between(t, q1, q3, color=col, alpha=0.25, lw=0)
    ax.plot(t, med, color=col, lw=2, label=f"{name} (median, IQR; 12 runs)")
ax.set_xlabel("Time (s)"); ax.set_ylabel("End-effector position error (cm)")
ax.legend(frameon=False, fontsize=7.5); ax.set_ylim(bottom=0)
ax.set_title("Error vs. time: all runs shown, median and IQR on top", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(out, "ch12_timeseries.png"), dpi=160); plt.close(fig)
print("saved to", out)
