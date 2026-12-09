"""出图后自动检查：色板的亮度对比 + PDF 的版面尺寸与字体类型（配套第 12 章 12.4A、12.15A 节）。

用法：
  python figure_check.py palette E69F00 0072B2 009E73 D55E00     # 检查一组颜色（十六进制，可带 #）
  python figure_check.py pdf out/success_vs_level_en.pdf [...]    # 检查 PDF（需要 poppler 的 pdfinfo / pdffonts）

palette：按 WCAG 2.1 对“相对亮度”和“对比度”的定义计算：
  L = 0.2126 R + 0.7152 G + 0.0722 B（R、G、B 先做 sRGB 反伽马），对比度 = (L1+0.05)/(L2+0.05)。
  WCAG 1.4.11 要求“理解内容所必需的图形对象”与相邻颜色的对比度 ≥ 3:1——这里用来检查各颜色与白色背景。
  颜色两两之间的亮度比，用来粗看“转成灰度后还能不能分开”；其中 1.5 这个阈值是本脚本的经验值，不是标准。
pdf：对照 IEEE 单栏 3.5 英寸 / 双栏 7.16 英寸，并列出字体类型，发现 Type 3 就报警。
这个脚本只能发现“机器能发现的问题”；图是否讲清楚了一个信息，仍要靠第 12 章的五秒测试。
"""
import re, shutil, subprocess, sys


def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(hexcolor):
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def ratio(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_palette(colors):
    L = {c: lum(c) for c in colors}
    white = 1.0
    print("颜色      相对亮度  对白底对比度  (≥3:1 ?)")
    for c in colors:
        r = ratio(L[c], white)
        print(f"#{c.lstrip('#').upper():<8}  {L[c]:.3f}     {r:5.2f}        {'ok' if r >= 3 else '偏低，细线/小标记可能看不清'}")
    print("\n两两亮度比（<1.5 的在灰度打印里容易分不开）：")
    for i, a in enumerate(colors):
        for b in colors[i + 1:]:
            r = ratio(L[a], L[b])
            print(f"  #{a.lstrip('#').upper()} vs #{b.lstrip('#').upper()}: {r:4.2f}{'   <-- 灰度下难分，请再加线型/标记区分' if r < 1.5 else ''}")


def check_pdf(path):
    if not (shutil.which("pdfinfo") and shutil.which("pdffonts")):
        print("需要 poppler 的 pdfinfo / pdffonts"); return
    info = subprocess.run(["pdfinfo", path], capture_output=True, text=True).stdout
    m = re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", info)
    w_in = float(m.group(1)) / 72 if m else float("nan")
    cols = "单栏(3.5 in)" if abs(w_in - 3.5) < 0.05 else "双栏(7.16 in)" if abs(w_in - 7.16) < 0.05 else "与 IEEE 单/双栏宽度都不符"
    fonts = subprocess.run(["pdffonts", path], capture_output=True, text=True).stdout.strip().splitlines()[2:]
    pat = re.compile(r"\s(Type 3|Type 1C?|TrueType(?: \(CID\))?|CID TrueType|CID Type 0C?(?: \(OT\))?|OpenType)\s")
    types = sorted({m.group(1) for l in fonts if (m := pat.search(l + " "))})
    emb = [l for l in fonts if len(l.split()) >= 5 and l.split()[-5] != "yes"]
    print(f"{path}: 宽 {w_in:.2f} in，{cols}；字体类型 {types or '无字体'}"
          f"{'；【警告】含 Type 3' if 'Type 3' in types else ''}{'；【警告】有未嵌入字体' if emb else ''}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("palette", "pdf"):
        print(__doc__); sys.exit(1)
    if sys.argv[1] == "palette":
        check_palette(sys.argv[2:])
    else:
        for p in sys.argv[2:]:
            check_pdf(p)
