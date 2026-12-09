#!/usr/bin/env python3
"""一键生成“能撑三年”的科研项目骨架（对应第 10、25 章）。

用法：
    python new_project.py my-grasp-project
会创建：
    my-grasp-project/
      README.md               # 一页纸：研究问题、当前状态、怎么复现
      pyproject.toml          # 依赖与工具配置（可配合 uv / pip）
      .gitignore
      configs/default.yaml    # 所有可调参数（不要硬编码在代码里）
      src/proj/__init__.py
      src/proj/metrics.py     # 指标函数（含 Wilson 区间），独立出来才好测试
      tests/test_metrics.py   # 边界用例
      scripts/                # 可执行入口（采集/训练/评测/画图）
      data/README.md          # 数据说明（原始数据不进 git，用 DVC/外部存储）
      runs/.gitkeep           # 每次运行一个目录（第 10 章 run_logger）
      notes/log.md            # 研究日志（第 10、18 章模板）
      notes/decisions.md      # 重要决策记录（为什么这样做）
"""
import pathlib, sys, textwrap

FILES = {
"README.md": """# {name}

> 一页纸：这个项目要回答什么问题？现在做到哪了？怎么复现？

- **研究问题**：（一句话，可证伪）
- **当前状态**：（日期 + 3 行以内）
- **复现**：`uv sync && pytest && python scripts/eval.py --config configs/default.yaml`
- **数据位置与版本**：见 `data/README.md`
- **实验记录**：见 `runs/` 与 `notes/log.md`
""",
"pyproject.toml": """[project]
name = "{pkg}"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["numpy", "pyyaml"]

[project.optional-dependencies]
dev = ["pytest", "ruff"]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
""",
".gitignore": """__pycache__/
*.pyc
.venv/
.ipynb_checkpoints/
data/raw/
data/processed/
runs/*
!runs/.gitkeep
*.bag
*.mcap
*.db3
.env
""",
"configs/default.yaml": """seed: 0
n_trials: 30
success:
  lift_height_m: 0.05
  hold_seconds: 3.0
""",
"src/{pkg}/__init__.py": "",
"src/{pkg}/metrics.py": '''import math


def wilson(k: int, n: int, z: float = 1.959964):
    """成功率 k/n 的 Wilson 区间。n=0 时抛出异常（不要悄悄返回 0）。"""
    if n <= 0:
        raise ValueError("n must be positive")
    if not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)
''',
"tests/test_metrics.py": '''import pytest
from {pkg}.metrics import wilson


def test_bounds_inside_unit_interval():
    for k, n in [(0, 10), (10, 10), (9, 10), (1, 1)]:
        lo, hi = wilson(k, n)
        assert 0.0 <= lo <= hi <= 1.0


def test_known_value():
    lo, hi = wilson(9, 10)          # 手算/权威实现对拍得到 0.596..0.982
    assert lo == pytest.approx(0.596, abs=2e-3)
    assert hi == pytest.approx(0.982, abs=2e-3)


def test_invalid_input():
    with pytest.raises(ValueError):
        wilson(1, 0)
    with pytest.raises(ValueError):
        wilson(11, 10)
''',
"scripts/.gitkeep": "",
"data/README.md": """# 数据说明

| 数据集 | 来源 | 采集日期 | 版本/哈希 | 存放位置 | 备注 |
|---|---|---|---|---|---|

原始数据不进 git；用 DVC / 外部存储 / 校内服务器，并在此记录版本。
""",
"runs/.gitkeep": "",
"notes/log.md": """# 研究日志

## YYYY-MM-DD
- **今天最有价值的一件事**：
- **做了什么 / 结果 / 判断**：
- **明天第一件事**：
""",
"notes/decisions.md": """# 重要决策记录

| 日期 | 决策 | 备选 | 理由 | 证据/链接 |
|---|---|---|---|---|
""",
}


def main(name: str):
    root = pathlib.Path(name)
    if root.exists():
        sys.exit(f"{root} 已存在，拒绝覆盖。")
    pkg = name.replace("-", "_").replace(" ", "_")
    for rel, content in FILES.items():
        path = root / rel.format(pkg=pkg)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.format(name=name, pkg=pkg) if "{" in content and rel in ("README.md", "pyproject.toml") else content.replace("{pkg}", pkg), encoding="utf-8")
    print(f"已创建 {root}/ 。下一步：cd {root} && git init && uv sync（或 pip install -e .[dev]）&& pytest")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(1)
    main(sys.argv[1])
