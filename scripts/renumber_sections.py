#!/usr/bin/env python3
"""把某章的二级标题 "## N.x" 按出现顺序重新编号（N.1, N.2, ...），并同步更新全站对这些小节号的引用。
引用形式："第 N.x 节"、"N.x 节"、"第 N 章 N.x"（全站），以及本章内的裸引用 "N.x"（只处理同一章号 N）。
本章裸引用替换前请先 grep 确认没有恰好等于 N.x 的普通小数。
用法: python scripts/renumber_sections.py docs/chapters/ch06-xxx.md
不处理 docs/case-study/。打印旧→新映射。
"""
import re, sys, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
heads = re.findall(r"^## (\d+)\.(\w+) ", s, flags=re.M)
if not heads: sys.exit("no numbered headings")
n = heads[0][0]
mapping, k = {}, 0
for ch, sub in heads:
    if ch != n: continue
    k += 1; mapping[f"{n}.{sub}"] = f"{n}.{k}"
changed = {o: v for o, v in mapping.items() if o != v}
print(changed)
if not changed: sys.exit(0)
# 先替换为占位符，避免链式替换
def apply(text, in_chapter):
    for i, (o, v) in enumerate(changed.items()):
        if in_chapter:
            text = re.sub(rf"^## {re.escape(o)} ", f"## @@{i}@@ ", text, flags=re.M)
        pats = [rf"(第\s*){re.escape(o)}(\s*节)", rf"(?<![\d.]){re.escape(o)}(\s*节)", rf"(第\s*{n}\s*章\s*){re.escape(o)}(?![\d])"]
        text = re.sub(pats[0], lambda m: f"{m.group(1)}@@{i}@@{m.group(2)}", text)
        text = re.sub(pats[1], lambda m: f"@@{i}@@{m.group(1)}", text)
        text = re.sub(pats[2], lambda m: f"{m.group(1)}@@{i}@@", text)
        if in_chapter:  # 本章内的裸引用，如“（9.4A）”“见 9.7”；排除小数后接数字/字母/%的情况
            text = re.sub(rf"(?<![\d.]){re.escape(o)}(?![\d%A-Za-z])", f"@@{i}@@", text)
    for i, (o, v) in enumerate(changed.items()):
        text = text.replace(f"@@{i}@@", v)
    return text
files = glob.glob(os.path.join(ROOT, "docs/chapters/*.md")) + glob.glob(os.path.join(ROOT, "docs/appendix/*.md")) + [os.path.join(ROOT, "docs/index.md"), os.path.join(ROOT, "docs/guide.md")]
for f in files:
    t = open(f, encoding="utf-8").read()
    t2 = apply(t, os.path.abspath(f) == os.path.abspath(path))
    if t2 != t:
        open(f, "w", encoding="utf-8").write(t2); print("updated", os.path.relpath(f, ROOT))
