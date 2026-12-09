# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import seed_part1
import seed_part2, seed_part3, seed_part4
T = seed_part1.T
ids = [t["id"] for t in T]
dup = {i for i in ids if ids.count(i) > 1}
assert not dup, dup
stages = ["选题","文献调研","实验设计与执行","数据分析","写作与绘图","投稿与审稿","开题与答辩","通用与效率"]
cats = []
for t in T:
    if t["category"] not in cats: cats.append(t["category"])
out = {"stages": stages, "categories": cats, "tools": T}
p = os.path.join(os.path.dirname(__file__), "..", "data", "tools_seed.json")
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(T), "tools;", sum(1 for t in T if t["repo"]), "github")
