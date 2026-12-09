#!/usr/bin/env python3
"""根据 docs/chapters 下已有的章节文件重新生成 mkdocs.yml 的 nav 段。
章节文件命名 chNN-*.md；附录 appX-*.md；标题取自 front matter 的 title。
"""
import re, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = [
    ("第一部分　科研思想", range(1, 6)),
    ("第二部分　方法全流程", range(6, 19)),
    ("第三部分　AI 辅助科研", range(19, 25)),
    ("第四部分　工具链实战", range(25, 28)),
]
def title_of(path):
    t = open(path, encoding="utf-8").read()
    m = re.search(r"^title:\s*(.+)$", t, re.M)
    return m.group(1).strip().strip('"') if m else os.path.basename(path)
def q(s):
    return '"' + s.replace('"', '\\"') + '"'
lines = ["nav:", "  - 首页: index.md", "  - 阅读指南: guide.md"]
files = {int(re.match(r"ch(\d+)", os.path.basename(p)).group(1)): p
         for p in glob.glob(os.path.join(ROOT, "docs/chapters/ch*.md"))}
for name, rng in PARTS:
    items = [(n, files[n]) for n in rng if n in files]
    if not items: continue
    lines.append(f"  - {q(name)}:")
    for n, p in items:
        lines.append(f"      - {q(title_of(p))}: chapters/{os.path.basename(p)}")
apps = sorted(glob.glob(os.path.join(ROOT, "docs/appendix/app*.md")))
if apps:
    lines.append('  - "附录":')
    for p in apps:
        lines.append(f"      - {q(title_of(p))}: appendix/{os.path.basename(p)}")
lines.append("  - 工具情报: tools/index.md")
if os.path.exists(os.path.join(ROOT, "docs/case-study/index.md")):
    lines += [
        "  - 案例研究：把论文讲成闭环:",
        "      - 导读: case-study/index.md",
        "      - 诊断报告: case-study/diagnosis.md",
        "      - 新故事线与大纲: case-study/outline.md",
        "      - 改前/改后对照: case-study/comparison.md",
        "      - 补实验清单: case-study/experiments-todo.md",
    ]
src = open(os.path.join(ROOT, "mkdocs.yml"), encoding="utf-8").read()
src = re.sub(r"\nnav:.*\Z", "\n", src, flags=re.S).rstrip("\n") + "\n" + "\n".join(lines) + "\n"
open(os.path.join(ROOT, "mkdocs.yml"), "w", encoding="utf-8").write(src)
print("nav updated:", len(lines), "lines")
