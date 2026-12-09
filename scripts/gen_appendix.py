#!/usr/bin/env python3
"""从各章自动生成附录 C（全书参考文献总表）与附录 D（待核实清单）。
每次增删章节或修改参考文献后运行： python scripts/gen_appendix.py
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
chapters = sorted(glob.glob(os.path.join(ROOT, "docs/chapters/ch*.md")))


def meta(path):
    t = open(path, encoding="utf-8").read()
    title = re.search(r"^title:\s*(.+)$", t, re.M).group(1).strip().strip('"')
    return t, title


refs_out = ["---", "title: 附录 C　全书参考文献总表（按章）", "date: 2026-12-09",
            "summary: 把各章“参考与延伸阅读”里的条目按章汇总，方便一次性查阅与批量检查链接。", "---", "",
            "# 附录 C　全书参考文献总表（按章）", "",
            "> 本表由 `scripts/gen_appendix.py` 从各章自动汇总，**条目以各章正文为准**。每条出处都是我打开过的页面或经 Crossref/arXiv 接口核对的；"
            "凡未能核对的，在各章里都标了「待核实」，见[附录 D](appD-to-verify.md)。", ""]
todo_out = ["---", "title: 附录 D　待核实与已知局限清单", "date: 2026-12-09",
            "summary: 全书中我没能完全核实、或需要你自己再确认的内容汇总（自动从各章抽取含“待核实”的段落）。", "---", "",
            "# 附录 D　待核实与已知局限清单", "",
            "> 这份清单由 `scripts/gen_appendix.py` 从各章中自动抽取含「待核实」的行。**这是诚实的底线**："
            "没能验证的内容我不会当作事实写，而是在这里列出来，请你以官方来源为准。", ""]
n_refs = n_todo = 0
for p in chapters:
    t, title = meta(p)
    base = os.path.basename(p)
    body = t.split("\n---\n", 1)[-1] if t.startswith("---") else t
    refs = re.findall(r"^\[\^[^\]]+\]:\s*(.+)$", body, re.M)
    if refs:
        refs_out.append(f"## [{title}](../chapters/{base})")
        refs_out.append("")
        for r in refs:
            refs_out.append(f"- {r.strip()}")
            n_refs += 1
        refs_out.append("")
    todos = [l.strip() for l in body.splitlines() if "待核实" in l and not l.strip().startswith("[^")]
    todos_ref = [l.strip() for l in body.splitlines() if "待核实" in l and l.strip().startswith("[^")]
    items = todos + todos_ref
    if items:
        todo_out.append(f"## [{title}](../chapters/{base})")
        todo_out.append("")
        for l in items:
            l = re.sub(r"^[-*]\s+", "", l)
            todo_out.append(f"- {l}")
            n_todo += 1
        todo_out.append("")
refs_out.insert(8, f"共汇总 **{n_refs}** 条。")
refs_out.insert(9, "")
todo_out.insert(8, f"共 **{n_todo}** 处。")
todo_out.insert(9, "")
open(os.path.join(ROOT, "docs/appendix/appC-references.md"), "w", encoding="utf-8").write("\n".join(refs_out) + "\n")
open(os.path.join(ROOT, "docs/appendix/appD-to-verify.md"), "w", encoding="utf-8").write("\n".join(todo_out) + "\n")
print("refs:", n_refs, "todo:", n_todo)
