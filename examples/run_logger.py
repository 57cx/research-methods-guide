"""最小可用的“实验运行记录器”（配套第 10 章）。
每次运行创建 runs/<时间戳>_<名称>/，保存：配置、随机种子、git 提交与是否有未提交改动、
Python/系统/pip 包版本、命令行、机器信息，并提供 log_trial() 追加每次试验结果（含失败）。
用法（作为模块）:
    from run_logger import Run
    run = Run("grasp_servo_L3", config={"method": "full", "level": "L3"}, seed=0)
    run.log_trial(trial_id=1, condition="obj3_L3", success=True, fail_type=None, note="")
    run.finish()
"""
import json, os, platform, random, subprocess, sys, time
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))

def _sh(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:  # 不要因为记录失败而中断实验
        return f"<error: {e}>"

class Run:
    def __init__(self, name, config, seed=0, root="runs"):
        self.t0 = datetime.now(JST)
        self.dir = os.path.join(root, f"{self.t0:%Y%m%d-%H%M%S}_{name}")
        os.makedirs(self.dir, exist_ok=False)
        random.seed(seed)
        meta = {
            "name": name,
            "started_at": self.t0.isoformat(timespec="seconds"),
            "config": config,
            "seed": seed,
            "argv": sys.argv,
            "git_commit": _sh(["git", "rev-parse", "HEAD"]),
            "git_dirty": bool(_sh(["git", "status", "--porcelain"])),
            "python": sys.version,
            "platform": platform.platform(),
            "pip_freeze": _sh([sys.executable, "-m", "pip", "freeze"]).splitlines(),
        }
        with open(os.path.join(self.dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        self.trials = open(os.path.join(self.dir, "trials.jsonl"), "a", encoding="utf-8")
        if meta["git_dirty"]:
            print("警告：有未提交的改动，结果将无法精确复现。请先 commit。", file=sys.stderr)

    def log_trial(self, **kw):
        kw["t"] = datetime.now(JST).isoformat(timespec="seconds")
        self.trials.write(json.dumps(kw, ensure_ascii=False) + "\n")
        self.trials.flush()  # 立刻落盘：断电/崩溃也不丢

    def finish(self):
        self.trials.close()
        with open(os.path.join(self.dir, "FINISHED"), "w") as f:
            f.write(datetime.now(JST).isoformat(timespec="seconds"))

if __name__ == "__main__":
    r = Run("demo", {"method": "demo"}, seed=0, root="/tmp/runs_demo")
    r.log_trial(trial_id=1, condition="demo", success=True, fail_type=None)
    r.log_trial(trial_id=2, condition="demo", success=False, fail_type="夹持滑脱")
    r.finish(); print("ok:", r.dir)
