"""生成可复现的“试验顺序表”（配套第 10 章 10.6）。
把 物体 × 扰动水平 × 重复次数 的全部组合打乱顺序（固定随机种子），写成 CSV，
实验时按表执行、做完一行勾一行。同一种子永远得到同一张表。
运行: python make_schedule.py 输出.csv [种子] [重复次数]
"""
import csv, itertools, random, sys

out = sys.argv[1] if len(sys.argv) > 1 else "schedule.csv"
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
reps = int(sys.argv[3]) if len(sys.argv) > 3 else 3
objects = ["mug", "box", "bottle", "tape"]            # 换成你的物体
levels = ["L0", "L1", "L2"]                              # 换成你的扰动水平
methods = ["baseline", "ours"]                           # 配对：同一初始条件两种方法都跑

rng = random.Random(seed)
# 每个 (物体, 水平, 重复编号) 是一个“初始条件”；两种方法在同一初始条件上各跑一次（配对）
conds = list(itertools.product(objects, levels, range(1, reps + 1)))
rng.shuffle(conds)
rows = []
for i, (o, l, r) in enumerate(conds, 1):
    order = methods[:]; rng.shuffle(order)               # 同一条件内，方法顺序也随机
    for m in order:
        rows.append({"seq": len(rows) + 1, "cond_id": f"{o}-{l}-{r}", "object": o, "level": l, "rep": r,
                     "method": m, "done": "", "success": "", "fail_type": "", "note": ""})
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"{len(rows)} 行 -> {out}（种子 {seed}）")
