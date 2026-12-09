#!/usr/bin/env python3
"""AI 使用记录本：边用边记，到时一键生成“人工智能使用声明”草稿。

字段对照《规范研究生学位论文与实践成果中人工智能工具使用指南》第七条：
工具名称、版本号、官方网址、具体用途、具体环节、参数设置、验证过程。

用法：
    python ai_usage_log.py add        # 交互式追加一条（写入 ai_usage_log.csv）
    python ai_usage_log.py report     # 按“环节”汇总，输出声明草稿（markdown）

注意：不要在记录里写入敏感信息（未公开数据、密钥、个人信息）。
本脚本只生成“草稿”，声明内容必须由你核实并对其负责；各校格式要求以本校通知为准。
"""
import csv, os, sys, datetime, collections

FILE = "ai_usage_log.csv"
FIELDS = ["date", "tool", "version", "url", "stage", "purpose", "params", "verification", "adopted"]
LABELS = {
    "date": "日期(YYYY-MM-DD)", "tool": "工具名称", "version": "版本/模型名（以界面或文档为准）",
    "url": "官方网址", "stage": "环节(选题/文献/实验与代码/分析/写作/绘图/答辩准备…)",
    "purpose": "具体用途（一句话）", "params": "参数设置（温度等；没有写“默认”）",
    "verification": "你做了什么验证", "adopted": "采纳程度(全部/部分/仅参考/未采纳)",
}


def add():
    new = not os.path.exists(FILE)
    row = {}
    for k in FIELDS:
        default = datetime.date.today().isoformat() if k == "date" else ""
        v = input(f"{LABELS[k]} [{default}]: ").strip() or default
        row[k] = v
    with open(FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    print("已记录。")


def report():
    if not os.path.exists(FILE):
        sys.exit("还没有记录。先运行 add。")
    rows = list(csv.DictReader(open(FILE, encoding="utf-8")))
    by_stage = collections.defaultdict(list)
    for r in rows:
        by_stage[r["stage"]].append(r)
    print("## 人工智能使用声明（草稿，请核实后使用）\n")
    print(f"共记录 {len(rows)} 条，涉及 {len(by_stage)} 个环节。\n")
    for stage, rs in by_stage.items():
        print(f"### {stage}")
        for r in rs:
            print(f"- {r['date']}：使用 {r['tool']}（{r['version']}，{r['url']}）{r['purpose']}；"
                  f"参数：{r['params']}；验证：{r['verification']}；采纳：{r['adopted']}。")
        print()
    print("> 以上工具均仅用于辅助；论文的核心论点、研究设计、实验与结论由作者本人提出并完成，作者对全部内容负责。"
          "（此句请仅在属实时保留。）")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("add", "report"):
        print(__doc__)
        sys.exit(1)
    add() if sys.argv[1] == "add" else report()
