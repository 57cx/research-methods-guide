---
title: 第 10 章　执行、记录与可复现：让半年后的你（和别人）能重做这个实验
date: 2026-12-09
summary: 项目目录结构、实验日志、版本与随机种子、机器人数据（rosbag2/MCAP）记录、复现性清单，以及一个可以直接用的最小运行记录器脚本。
tags: [方法全流程, 可复现, 实验日志, 版本控制, 数据管理, rosbag2]
---

# 第 10 章　执行、记录与可复现：让半年后的你（和别人）能重做这个实验

!!! abstract "本章你会得到什么"
    - 一套**项目目录结构**和**命名规则**；
    - “每个结果都能追溯”的最低实现：配置、种子、代码版本、环境、原始数据；
    - 机器人数据怎么记录（rosbag2 / MCAP / 视频 / 人工记录）；
    - 一个可运行的**运行记录器**（`examples/run_logger.py`）；
    - 一份复现性检查清单，对应国际上常用的做法。

## 10.1 为什么“可复现”首先是为你自己

多数人把“可复现”当成“为了让别人复现我的论文”。但最大的受益者是**未来的你**：三个月后审稿人要你补一个实验、导师让你重画一张图、你要写学位论文第 4 章——这时你需要知道**当时到底用了哪个版本的代码、哪份数据、什么参数**。如果答案是“好像是上周那个脚本”，你会花一周时间重做。

Sandve 等人的《可复现计算研究的十条简单规则》给出的核心思想是 [^sandve]：

1. 对每个结果，记录它是怎么产生的；
2. 避免手工的数据操作步骤；
3. 存档所有外部程序的确切版本；
4. 对所有自定义脚本做版本控制；
5. 记录所有中间结果，尽量使用标准化格式；
6. 对含随机性的分析，记下随机种子；
7. 始终保存图背后的原始数据；
8. 生成分层的分析输出，以便逐层检查细节；
9. 把文字陈述与底层结果连接起来；
10. 为脚本、运行与结果提供公开访问。

这些规则里没有一条是“高深”的，它们都是**纪律**。

## 10.2 项目结构：先把东西放对地方

Wilson 等人的《科学计算的“足够好”实践》总结了六个主题：数据管理、软件、协作、项目组织、变更追踪和稿件写作；其中项目组织的建议是：**每个项目放在自己的目录里；文档放 `doc`，原始数据与元数据放 `data`，清理和分析生成的文件放 `results`，源码放 `src`，外部脚本或编译程序放 `bin`；文件命名要反映内容或功能** [^wilson]。

一个适合你的目录（可以直接复制）：

```text
grasp-servo/                      # 一个项目一个仓库
├── README.md                     # 一页：目标、如何运行、如何复现主结果
├── CHANGELOG.md                  # 每次“重要变更”一行（含日期、原因）
├── protocol/                     # 第 8 章：研究问题卡、评测协议（评测前冻结）
├── configs/                      # 所有参数（yaml），一次实验一份
├── src/                          # 源码（可 pip install -e .）
├── scripts/                      # 运行入口：train.py / eval.py / plot.py
├── data/
│   ├── raw/                      # 原始数据：只读，不覆盖
│   └── processed/                # 由脚本生成，可删可重建
├── runs/                         # 每次运行一个目录（见 10.4）
├── results/                      # 汇总表、图的源数据（CSV）
├── figures/                      # 论文图（由脚本生成，不手工改）
├── notebooks/                    # 探索用，结论要回写进脚本
└── docs/                         # 笔记、周报、会议记录
```

**命名规则**：日期用 `YYYYMMDD`；实验目录 `日期_任务_变体`（如 `20261209_servo_L3_full`）；不要用 `final`、`final2`、`真的最终版`——用版本号或 git 标签。

## 10.3 版本控制：代码、配置、数据三件套

- **代码**：用 Git。提交要小、频繁、写清楚“为什么”（Wilson 等建议“保持变更小、频繁分享变更”[^wilson]）。每个实验记录 `git rev-parse HEAD`，并检查工作区是否干净（有未提交改动时实验不可复现）。
- **配置**：所有参数写进配置文件（YAML），而不是散落在代码里或靠命令行临时输入。每次运行把配置**原样复制**进运行目录。配置管理工具如 Hydra、OmegaConf 可以帮忙（见[工具情报](../tools/index.md)）。
- **数据**：大文件不要直接塞进 Git。用 DVC 或 Git LFS 之类做数据版本（见工具页），或者至少在 `data/README.md` 里写清楚数据来源、采集日期、校验和（`sha256sum`）。
- **环境**：记录 Python 包版本（`pip freeze` / `uv.lock` / `environment.yml`）、系统版本、驱动版本；真机项目还要记录 **SDK/固件版本**（机械臂、相机、机器人）。更稳妥的做法是用容器（Docker）固定环境，把 `Dockerfile` 放进仓库。

!!! tip "原始数据只读"
    Wilson 等的第一条数据管理建议是**保存原始数据**，并**备份在不止一个位置** [^wilson]。实际做法：采集后立即把原始数据复制到另一块盘/服务器，把文件权限设为只读；**所有处理都由脚本从原始数据重新生成**，不要手工改。

## 10.4 一次运行 = 一个目录

每次实验运行（一次训练、一组评测）创建一个目录，里面至少包含：

| 文件 | 内容 |
|---|---|
| `meta.json` | 开始时间（带时区）、配置、随机种子、命令行、git 提交、是否有未提交改动、Python/系统/包版本 |
| `trials.jsonl` | 每次试验一行：编号、条件 ID、结果、失败类型、备注、时间戳（**失败也记**） |
| `raw/` | 原始数据：rosbag2/MCAP、视频、相机图像 |
| `FINISHED` | 正常结束标记（缺它说明运行中断，数据要谨慎使用） |

本仓库提供了一个最小实现：[`examples/run_logger.py`](https://github.com/57cx/research-methods-guide/blob/main/examples/run_logger.py)。我在本机测试：创建运行、记录两次试验（一次成功、一次失败并标注“夹持滑脱”）、写出 `FINISHED`，结果如下（节选）：

```json
{"trial_id": 1, "condition": "demo", "success": true, "fail_type": null, "t": "2026-12-09T23:05:01+09:00"}
{"trial_id": 2, "condition": "demo", "success": false, "fail_type": "夹持滑脱", "t": "2026-12-09T23:05:01+09:00"}
```

用法很简单：

```python
from run_logger import Run
run = Run("servo_L3_full", config=cfg, seed=0)   # 创建目录并写 meta.json
for i, cond in enumerate(conditions, 1):
    ok, why = do_one_trial(cond)
    run.log_trial(trial_id=i, condition=cond, success=ok, fail_type=why)  # 立即落盘
run.finish()
```

要点：**每次试验立即落盘**（崩溃不丢）、**失败和成功同等对待**、**时间戳带时区**。如果你已经在用 Weights & Biases、MLflow、SwanLab、TensorBoard 等实验跟踪工具，它们能提供更完善的界面和比较功能；但无论用什么，**别把“唯一的记录”放在一个你无法完整导出的服务里**。

## 10.5 机器人数据怎么记

1. **传感器与控制数据**：使用 ROS 2 的 `ros2 bag record` 记录话题，官方教程给出了录制与回放的基本用法 [^rosbag]。rosbag2 支持的存储格式有 SQLite3 和 MCAP（后者在仓库“工具情报”里有收录）；**记录前先确认你要的话题、频率、带宽**，高分辨率图像和点云会产生很大的数据量。
2. **视频**：每次试验同步录一段第三视角视频（手机即可），用于判据复核和失败分类。文件名带条件 ID 和试验编号，与 `trials.jsonl` 对应。
3. **元数据**：每次试验记录物体 ID、初始位姿格点、扰动水平、光照、电池电量、环境温度（若相关）、操作者。
4. **标定**：记录每次标定的日期和结果（手眼标定矩阵、相机内参），并把标定文件与当次运行绑定；**重新标定后之前的数据不可混用**，需要在日志中明确分段。
5. **硬件/软件版本**：机器人固件、机械臂 SDK、相机驱动、ROS 发行版。

!!! warning "最容易丢的东西：失败试验"
    失败时人往往下意识“再来一次”，并且没有保存那次数据。**规则：先保存，再重试。** 这与第 4 章的诚信要求一致，也是第 11 章失败分析的原料。

## 10.6 随机性与种子

- 代码里的随机性（PyTorch、NumPy、Python `random`）：显式设置并**记录**种子。注意：设置种子**不保证**跨硬件/跨版本完全一致（GPU 的某些算子是非确定性的）；因此要记录环境，并对关键结果**多种子重复**，报告分布而不是单次结果 [^henderson-ref]。
- 实验中的随机性（物体摆放、扰动）：提前用固定种子**生成实验序列表**（哪一次试验用哪个初始条件），打印出来按表执行。这既保证随机化，又可复现。

## 10.7 实验日志（笔记本）

代码和数据之外，还需要一本**人读的日志**。每天一条，格式固定：

```text
2026-12-09 (Wed)
目标：验证 L3 扰动下伺服是否降低接近误差（H2）
做了什么：run 20261209_servo_L3_full（commit a1b2c3d，config servo_v3.yaml）
结果：成功 23/30；失败 7 次（接近失败 4，夹持滑脱 2，急停 1）
意外：相机在第 18 次后出现自动曝光变化，截图在 runs/.../img_018.png
决定：明天固定曝光再测 30 次；今天的 18 次之后数据标为“曝光变化”，单独分析
待办：补 L2 组；向导师确认 Δ 是否合理
```

第 5 章的“失败案例复盘表”和这里的日志互补：日志记**发生了什么**，复盘记**学到了什么**。

## 10.8 开跑之前：生成一张可复现的试验顺序表

真机实验里最容易发生的“不知不觉的偏差”是**顺序**：先把容易的物体都跑完，或者基线跑上午、我们的方法跑下午（光照、电池、电机温度都变了）。解决办法是**在开跑之前就用固定随机种子生成顺序表**，打印出来照着做：

- 物体 × 扰动水平 × 重复编号，所有组合打乱顺序；
- **配对设计**：同一个初始条件上两种方法都跑，且方法的先后顺序也随机（抵消疲劳、预热等顺序效应）；
- 表里预留 `done / success / fail_type / note` 列，做完一行填一行——这就是你的纸质原始记录。

脚本 [`examples/make_schedule.py`](https://github.com/57cx/research-methods-guide/blob/main/examples/make_schedule.py) 做的就是这件事。我在本机运行 `python make_schedule.py sch.csv 0 3`（4 个物体 × 3 个水平 × 3 次重复 × 2 种方法 = 72 行），再用同一种子运行一次，两次输出 `cmp` 比较**完全相同**。表的前几行：

```csv
seq,cond_id,object,level,rep,method,done,success,fail_type,note
1,mug-L0-1,mug,L0,1,baseline,,,,
2,mug-L0-1,mug,L0,1,ours,,,,
3,bottle-L0-2,bottle,L0,2,baseline,,,,
4,bottle-L0-2,bottle,L0,2,ours,,,,
```

这样做的价值有三点：**随机化是真的随机化**（不是“我感觉随机”）；**别人能复现你的实验顺序**；**中途出问题时你知道做到第几行**。物体、水平、方法名换成你自己的即可。

## 10.9 数据进入分析之前：先做“体检”

人会犯错：忘了记某次失败、手工改了 CSV、实验中途中断。**分析脚本跑出漂亮的数字之前，先确认输入没有问题。** 脚本 [`examples/verify_run.py`](https://github.com/57cx/research-methods-guide/blob/main/examples/verify_run.py) 检查一个运行目录是否“可信”：

| 检查 | 级别 | 为什么 |
|---|---|---|
| `meta.json` 字段齐全 | ERROR | 缺了就无法追溯 |
| `trials.jsonl` 每行是合法 JSON | ERROR | 手工编辑常引入格式错误 |
| `success` 必须是布尔值 | ERROR | `"yes"`、`1`、空值会让统计悄悄出错 |
| 失败试验必须有 `fail_type` | ERROR | 否则无法做失败模式分析 |
| `trial_id` 连续、不重复 | ERROR | **断号 = 有试验没被记录**，极可能是“失败后重来”没存 |
| 时间戳带时区 | ERROR | 跨天、跨设备对齐 rosbag 时需要 |
| 有 `FINISHED` 标记 | WARN | 缺它说明运行中断 |
| `git_dirty` 为真 | WARN | 运行时有未提交的改动 |

对正常运行目录，输出是：

```text
== /tmp/runs_demo/20261209-234238_demo：2 次试验，0 个 ERROR，1 个 WARN
  WARN  没有记录到 git 提交
```

（这里的 WARN 是因为本机沙箱没有 git 仓库，没记录到提交；在你的项目里应当为空。）我再手工“弄坏”一个目录——删掉 `FINISHED`、追加一行失败但没填原因且没带时区的记录、并让 trial_id 从 2 跳到 4——输出是：

```text
== /tmp/runs_demo/bad：3 次试验，3 个 ERROR，2 个 WARN
  ERROR 第 3 行失败但没有 fail_type
  ERROR 第 3 行时间戳没有时区
  ERROR trial_id 不连续：[1, 2, 4]（可能有试验没记录——失败试验也要记）
  WARN  没有记录到 git 提交
  WARN  没有 FINISHED：运行可能中断，数据需谨慎使用
```

三种常见的错误全被抓到了。**建议把它加进你的分析脚本开头**，不通过就不往下跑；也可以放进 pre-commit 或 CI。

## 10.10 数据的保管：备份、校验、命名

原始数据是实验室里最贵的东西——它花的是真机时间。三条习惯：

1. **备份**：常说的“3-2-1”是 3 份拷贝、2 种不同介质、1 份异地。对学生课题，最低要求是**至少两处**（实验室电脑 + 移动硬盘/学校云盘），并且**真的试过恢复**；
2. **校验**：原始数据落盘后立刻 `sha256sum` 生成校验清单，放在同一目录；备份后比对一次。大文件拷贝过程中损坏并不罕见；
3. **命名**：`日期_场景_物体_条件_序号`，不用空格和中文标点；**不改名**，因为 `trials.jsonl` 靠名字关联到视频和 rosbag。

另外，**只读**：原始数据目录设为只读（`chmod -R a-w raw/`），分析一律在副本或派生目录进行。

## 10.11 论文发表之后：把代码和数据打包出去

论文被接收或学位论文通过之后，别人（也包括一年后的你）要想复现，需要一个**稳定的引用对象**。GitHub 仓库会被改、被删、被重命名，不够稳定。GitHub 官方文档介绍了一种做法：用数据归档工具 Zenodo 归档 GitHub 仓库，并在你每次创建新的 release 时发放一个 DOI；文档同时提醒：Zenodo 只能访问公开仓库、仓库里要带上许可证，让读者知道如何复用 [^ghcite]。

打包前的清单：

- [ ] 仓库里没有密码、密钥、个人信息、未获授权的第三方数据（第 4 章）；
- [ ] README 写明**一条命令**复现主表格的数字；
- [ ] 许可证明确（代码、数据可以不同许可）；
- [ ] 大文件（视频、rosbag）单独放，README 里给下载链接与校验值；
- [ ] 在论文的“代码与数据可用性”声明里写上 DOI 或稳定链接；
- [ ] **导师、实验室和资助方对开放的要求已确认**——有些数据或代码不能公开，这时写清楚不能公开的原因与申请获取的方式，比含糊带过更好。

## 10.12 复现性清单

机器学习领域的会议已经把这类要求**制度化**。Pineau 等人对 NeurIPS 2019 复现性项目的报告介绍了该项目的三个组成部分，包括代码提交政策、一份复现性清单等 [^pineau]。你的论文/学位论文可以自查一份类似的清单：

- [ ] 代码已整理，并有 README，写明如何运行主实验；
- [ ] 依赖版本已固定（lock 文件/容器）；
- [ ] 数据来源与获取方式说明（自采数据写明采集条件；能公开的公开）；
- [ ] 评测协议与成功判据完整描述；
- [ ] 随机种子/随机化方案说明；
- [ ] 报告了次数、区间/方差，而非只有均值；
- [ ] 超参数搜索范围与最终选择说明；
- [ ] 计算资源与用时说明；
- [ ] 失败案例与局限性说明；
- [ ] 每个表格、图都有对应脚本和源数据；
- [ ] 许可（License）明确；
- [ ] 若使用 AI 工具，已在声明中记录（第 4 章）。

## 10.13 现实一点：一个“够用”的最低方案

如果你觉得上面太多，**从下面四件事开始，一周就能做到**：

1. 用 Git 管理代码，**每次实验前先 commit**；
2. 用一个配置文件控制参数，并把它复制进运行目录；
3. 所有评测都用 `run_logger.py`（或同类）记录，失败也记；
4. 原始数据只读 + 备份 + `sha256sum`。

其余的（容器化、数据版本、自动化流水线）可以逐步添加。**可复现性是习惯，不是一次性工程。**

## 10.14 本章清单

- [ ] 项目有统一目录结构和命名规则；
- [ ] 原始数据只读并备份在 ≥2 处；
- [ ] 每个结果能追溯到：代码 commit、配置、种子、环境、原始数据；
- [ ] 每次试验即时落盘，失败也记录；
- [ ] 标定与硬件/软件版本被记录并与运行绑定；
- [ ] 写实验日志，记录意外与决定；
- [ ] 开跑前用固定种子生成试验顺序表，配对且随机；
- [ ] 分析前用脚本“体检”：trial_id 连续、失败有原因、时间戳带时区；
- [ ] 原始数据有校验和与至少两处备份；
- [ ] 用复现性清单自查。

## 参考与延伸阅读

[^sandve]: G. K. Sandve, A. Nekrutenko, J. Taylor, E. Hovig, *Ten Simple Rules for Reproducible Computational Research*, PLOS Computational Biology 9(10): e1003285 (2013)：<https://doi.org/10.1371/journal.pcbi.1003285>。
[^wilson]: G. Wilson 等，*Good enough practices in scientific computing*, PLOS Computational Biology 13(6): e1005510 (2017)：<https://doi.org/10.1371/journal.pcbi.1005510>（“Box 1. Summary of practices”）。
[^rosbag]: ROS 2 文档（Jazzy），*Recording and playing back data*：<https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Recording-And-Playing-Back-Data/Recording-And-Playing-Back-Data.html>（你的 ROS 2 发行版不同时请选择对应版本文档）。
[^henderson-ref]: P. Henderson 等，*Deep Reinforcement Learning that Matters*，arXiv:1709.06560：<https://arxiv.org/abs/1709.06560>。
[^ghcite]: GitHub Docs, *Referencing and citing content*：<https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content>。
[^pineau]: J. Pineau 等，*Improving Reproducibility in Machine Learning Research (A Report from the NeurIPS 2019 Reproducibility Program)*，arXiv:2003.12206：<https://arxiv.org/abs/2003.12206>。

**延伸阅读**

- 本章脚本：[`examples/run_logger.py`](https://github.com/57cx/research-methods-guide/blob/main/examples/run_logger.py)、[`examples/make_schedule.py`](https://github.com/57cx/research-methods-guide/blob/main/examples/make_schedule.py)、[`examples/verify_run.py`](https://github.com/57cx/research-methods-guide/blob/main/examples/verify_run.py)。
- 工具情报页里“实验管理与复现”类别：DVC、Hydra、MLflow、W&B、SwanLab、Docker 等（[工具情报](../tools/index.md)）。
