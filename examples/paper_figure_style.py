"""第 12 章示例：按版面尺寸出一张“可以直接放进论文”的图，并检查 PDF 里的字体。

要点：
 1. 图的宽度按最终版面定（IEEE 单栏 3.5 英寸、双栏 7.16 英寸，见 IEEE Author Center），
    不要画大了再缩小——缩小后字会变得太小；
 2. 字号按最终尺寸设（这里 8 pt），线宽、标记大小随之调整；
 3. pdf.fonttype = 42：让 matplotlib 在 PDF 中嵌入 TrueType 字体，而不是默认的 Type 3；
 4. 中文图（学位论文用）：给出中文字体候选列表，找不到时明确报错，而不是悄悄显示成方框。
数据：第 11 章结果表中的示意数据（三个扰动水平，每格 60 次）。
运行: python examples/paper_figure_style.py [输出目录]   需要 matplotlib；检查字体需要 poppler 的 pdffonts
"""
import os, shutil, subprocess, sys
from math import sqrt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

out = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(out, exist_ok=True)
Z = 1.959963984540054
IEEE_SINGLE_COL_IN = 3.5

def wilson(k, n, z=Z):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

data = {"Open-loop": [57, 40, 21], "Re-observe (ours)": [58, 51, 39]}  # 成功次数，每格 n = 60
N, levels = 60, ["L1", "L2", "L3"]
style = {"Open-loop": ("#E69F00", "s", "--"), "Re-observe (ours)": ("#0072B2", "o", "-")}

plt.rcParams.update({
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.linewidth": 0.6, "lines.linewidth": 1.0, "lines.markersize": 4,
    "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.spines.top": False, "axes.spines.right": False,
})

def draw(ax, labels):
    for m, ks in data.items():
        c, mk, ls = style[m]
        ps = [k / N for k in ks]
        lo = [p - wilson(k, N)[0] for p, k in zip(ps, ks)]
        hi = [wilson(k, N)[1] - p for p, k in zip(ps, ks)]
        ax.errorbar(range(3), ps, yerr=[lo, hi], color=c, marker=mk, linestyle=ls, capsize=2, label=m)
    ax.set_xticks(range(3), levels)
    ax.set_ylim(0, 1)
    ax.set_xlabel(labels[0]); ax.set_ylabel(labels[1])
    ax.legend(frameon=False, loc="lower left")

# 英文版（投稿用）
fig, ax = plt.subplots(figsize=(IEEE_SINGLE_COL_IN, 2.2), constrained_layout=True)
draw(ax, ("Disturbance level", "Success rate (95% Wilson CI)"))
pdf_en = os.path.join(out, "success_vs_level_en.pdf")
fig.savefig(pdf_en); plt.close(fig)
print(f"写出 {pdf_en}，尺寸 {IEEE_SINGLE_COL_IN} x 2.2 英寸")

# 中文版（学位论文用）：按候选列表找中文字体
cands = ["SimSun", "Songti SC", "Noto Serif CJK SC", "Noto Sans CJK SC", "Source Han Serif SC", "WenQuanYi Zen Hei"]
have = {f.name for f in font_manager.fontManager.ttflist}
zh = next((c for c in cands if c in have), None)
if zh is None:
    print("未找到中文字体：请安装宋体/思源宋体等，或修改候选列表。不要让中文显示成方框。")
else:
    plt.rcParams["font.family"] = [zh, "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(IEEE_SINGLE_COL_IN, 2.2), constrained_layout=True)
    draw(ax, ("扰动水平", "成功率（95% Wilson 区间）"))
    pdf_zh = os.path.join(out, "success_vs_level_zh.pdf")
    fig.savefig(pdf_zh); plt.close(fig)
    print(f"写出 {pdf_zh}，中文字体：{zh}")

# 检查 PDF 中的字体类型
if shutil.which("pdffonts"):
    for f in [pdf_en] + ([pdf_zh] if zh else []):
        lines = subprocess.run(["pdffonts", f], capture_output=True, text=True).stdout.splitlines()
        a, b = lines[0].index("type"), lines[0].index("encoding")  # 按表头定位“type”列
        rows = lines[2:]
        kinds = sorted({r[a:b].strip() for r in rows})
        bad = [r for r in rows if r[a:b].strip() == "Type 3"]
        print(f"{os.path.basename(f)}: {len(rows)} 个字体，类型 {kinds}，{'有 Type 3 字体！' if bad else '没有 Type 3 字体'}")
else:
    print("未安装 pdffonts，跳过字体检查")
