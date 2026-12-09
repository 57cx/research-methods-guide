"""检查一个运行目录（run_logger.py 生成）是否“可信”：数据进入分析之前先过一遍。
运行: python verify_run.py runs/<某次运行目录> [...更多目录]
检查项：meta.json 字段齐全；FINISHED 存在；trials.jsonl 逐行可解析；trial_id 连续无重复；
success 是布尔值；失败必须有 fail_type、成功不应有；时间戳带时区；git_dirty 为 True 时提示。
退出码：有 ERROR 返回 1。
"""
import json, os, sys
from datetime import datetime

REQUIRED_META = ["name", "started_at", "config", "seed", "argv", "git_commit", "git_dirty", "python", "platform"]

def check(d):
    errs, warns = [], []
    mp, tp = os.path.join(d, "meta.json"), os.path.join(d, "trials.jsonl")
    if not os.path.exists(mp): errs.append("缺少 meta.json")
    else:
        meta = json.load(open(mp, encoding="utf-8"))
        for k in REQUIRED_META:
            if k not in meta: errs.append(f"meta.json 缺字段 {k}")
        if meta.get("git_dirty"): warns.append("git_dirty=True：运行时有未提交改动，无法精确复现")
        if str(meta.get("git_commit", "")).startswith("<error") or not meta.get("git_commit"): warns.append("没有记录到 git 提交")
    if not os.path.exists(os.path.join(d, "FINISHED")): warns.append("没有 FINISHED：运行可能中断，数据需谨慎使用")
    if not os.path.exists(tp): errs.append("缺少 trials.jsonl"); return errs, warns, 0
    ids, n = [], 0
    for ln, line in enumerate(open(tp, encoding="utf-8"), 1):
        if not line.strip(): continue
        try: r = json.loads(line)
        except Exception: errs.append(f"第 {ln} 行不是合法 JSON"); continue
        n += 1; ids.append(r.get("trial_id"))
        s = r.get("success")
        if not isinstance(s, bool): errs.append(f"第 {ln} 行 success 不是布尔值：{s!r}")
        if s is False and not r.get("fail_type"): errs.append(f"第 {ln} 行失败但没有 fail_type")
        if s is True and r.get("fail_type"): warns.append(f"第 {ln} 行成功却有 fail_type：{r.get('fail_type')!r}")
        try:
            if datetime.fromisoformat(r["t"]).tzinfo is None: errs.append(f"第 {ln} 行时间戳没有时区")
        except Exception: errs.append(f"第 {ln} 行时间戳缺失或格式不对")
    if len(set(ids)) != len(ids): errs.append("trial_id 有重复")
    if ids and all(isinstance(i, int) for i in ids) and sorted(ids) != list(range(min(ids), min(ids) + len(ids))):
        errs.append(f"trial_id 不连续：{sorted(ids)}（可能有试验没记录——失败试验也要记）")
    return errs, warns, n

if __name__ == "__main__":
    bad = 0
    for d in sys.argv[1:]:
        e, w, n = check(d)
        print(f"== {d}：{n} 次试验，{len(e)} 个 ERROR，{len(w)} 个 WARN")
        for x in e: print("  ERROR", x)
        for x in w: print("  WARN ", x)
        bad += bool(e)
    sys.exit(1 if bad else 0)
