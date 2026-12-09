"""第 25 章示例：实验前的“环境体检”。在每次正式实验前运行一次，结果写进实验日志。

检查项（缺什么就报什么，不会修改系统）：
  1. Python 版本；
  2. 关键包能否导入及版本（numpy、pyrealsense2、piper_sdk、unitree_sdk2py、rclpy）；
  3. CAN 接口是否存在、是否处于 up 状态（读 /sys/class/net，只适用于 Linux）；
  4. 当前目录是否是 Git 仓库、是否有未提交改动；
  5. 磁盘剩余空间（录 rosbag2 前尤其要看）。
运行: python examples/env_check.py [CAN 接口名，默认 can0]
"""
import importlib, os, platform, shutil, subprocess, sys

CAN = sys.argv[1] if len(sys.argv) > 1 else "can0"
PKGS = ["numpy", "pyrealsense2", "piper_sdk", "unitree_sdk2py", "rclpy"]
ok_all = True

def report(name, ok, detail):
    global ok_all
    ok_all &= ok
    print(f"[{'OK ' if ok else '!! '}] {name:<22} {detail}")

report("Python", sys.version_info >= (3, 8), platform.python_version())

for p in PKGS:
    try:
        m = importlib.import_module(p)
        report(f"import {p}", True, getattr(m, "__version__", "已安装（无版本属性）"))
    except Exception as e:
        report(f"import {p}", False, f"无法导入：{type(e).__name__}")

net = f"/sys/class/net/{CAN}"
if os.path.isdir(net):
    state = open(os.path.join(net, "operstate")).read().strip()
    report(f"CAN 接口 {CAN}", state in ("up", "unknown"), f"operstate = {state}")
else:
    report(f"CAN 接口 {CAN}", False, "不存在（未插 USB-CAN，或未激活）")

try:
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
    report("Git", not dirty, f"HEAD {head}，" + ("有未提交改动，先 commit 再做实验" if dirty else "工作区干净"))
except Exception:
    report("Git", False, "当前目录不是 Git 仓库")

free_gb = shutil.disk_usage(".").free / 1e9
report("磁盘剩余", free_gb > 50, f"{free_gb:.0f} GB（录制图像话题前建议留足空间，阈值 50 GB 可按需修改）")

print("结论：", "全部通过" if ok_all else "有未通过项，正式实验前请处理或在日志中注明")
