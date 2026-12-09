#!/usr/bin/env python3
"""检查“AI 润色/翻译后的文本”有没有悄悄改动关键信息。

用法：
    python check_rewrite.py original.tex rewritten.tex

检查三类东西（只是“报警器”，不能代替人读）：
1. 数字：原文里的数字（含小数、百分号）是否都还在；有没有新增数字
2. LaTeX 引用与标签：\\cite{...}、\\ref{...}、\\label{...} 的 key 是否一致
3. 强度词：把“可能/might/may”之类改成“证明/prove/demonstrate”之类，会改变结论强度
"""
import re, sys
from collections import Counter

NUM = re.compile(r"\d+(?:\.\d+)?%?")
KEYS = re.compile(r"\\(cite[a-z]*|ref|eqref|label)\{([^}]*)\}")
WEAK = ["可能", "或许", "大概", "倾向于", "may", "might", "could", "suggest", "appear", "likely", "tend"]
STRONG = ["证明", "表明", "一定", "显著", "必然", "prove", "demonstrate", "show that", "significantly", "clearly", "always", "guarantee"]


def count_words(text, words):
    low = text.lower()
    return Counter({w: low.count(w.lower()) for w in words if low.count(w.lower())})


def main(a, b):
    A, B = open(a, encoding="utf-8").read(), open(b, encoding="utf-8").read()
    # 先去掉 \cite{smith2024} 这类 key，避免把 key 里的年份当作“数字”
    strip = lambda s: re.sub(r"\\[A-Za-z]+\{[^}]*\}", " ", s)
    na, nb = Counter(NUM.findall(strip(A))), Counter(NUM.findall(strip(B)))
    lost, added = na - nb, nb - na
    ka, kb = Counter(KEYS.findall(A)), Counter(KEYS.findall(B))
    klost, kadded = ka - kb, kb - ka
    wa, wb = count_words(A, WEAK), count_words(B, WEAK)
    sa, sb = count_words(A, STRONG), count_words(B, STRONG)
    ok = True
    if lost:
        ok = False; print("数字丢失/改变:", dict(lost))
    if added:
        ok = False; print("新增数字(原文没有):", dict(added))
    if klost or kadded:
        ok = False; print("LaTeX 引用/标签变化: 丢失", dict(klost), " 新增", dict(kadded))
    if wa != wb:
        print("弱化词(可能/may…)计数变化:", dict(wa), "->", dict(wb))
        ok = False
    if sb - sa:
        print("强化词(证明/prove…)增加:", dict(sb - sa))
        ok = False
    print("\n未发现问题（仍需人工通读）" if ok else "\n发现差异：请逐项人工确认")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    main(*sys.argv[1:])
