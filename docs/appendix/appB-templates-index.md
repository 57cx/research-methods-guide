---
title: 附录 B　模板、清单与脚本索引
date: 2026-12-09
summary: 全书所有可直接套用的模板、清单、提示词与可运行脚本的索引，按用途分组并指向所在章节。
tags: [附录, 模板, 清单, 脚本]
---

# 附录 B　模板、清单与脚本索引

> 想“直接拿来用”的内容都在这里。脚本在仓库的 `examples/` 目录（<https://github.com/57cx/research-methods-guide/tree/main/examples>），带“真实运行输出”的会在对应章节里贴出。

## B.1 文档模板

| 用途 | 位置 |
|---|---|
| 好问题的 5 项检查清单 | [第 2 章 2.3](../chapters/ch02-good-problems-and-taste.md) |
| AI 使用声明模板 | [第 4 章 4.12](../chapters/ch04-integrity-and-norms.md) |
| 一个季度（12 周）的节奏模板 | [第 5 章 5.14](../chapters/ch05-mindset-and-rhythm.md) |
| 失败案例复盘模板 | [第 5 章 5.17](../chapters/ch05-mindset-and-rhythm.md) |
| 选题备忘录（与导师讨论） | [第 6 章](../chapters/ch06-choosing-and-narrowing-topics.md) |
| 问题—假设—指标卡 | [第 8 章 8.15](../chapters/ch08-questions-hypotheses-metrics.md) |
| 实验设计文档骨架 | [第 9 章 9.16](../chapters/ch09-experiment-design.md) |
| 实验日志模板、复现性清单 | [第 10 章](../chapters/ch10-execution-logging-reproducibility.md) |
| 分析计划模板 | [第 11 章 11.21](../chapters/ch11-data-analysis-statistics.md) |
| 摘要与引言的故事骨架 | [第 14 章 14.11](../chapters/ch14-storyline-and-closed-loop.md) |
| 回复信结构与模板 | [第 15 章 15.11](../chapters/ch15-submission-and-rebuttal.md) |
| 开题报告完整骨架（抓取方向） | [第 16 章 16.4](../chapters/ch16-thesis-proposal.md) |
| 导师汇报一页纸 | [第 18 章 18.6](../chapters/ch18-time-and-advisor.md) |
| 一页纸实验协议 | [第 26 章 26.10](../chapters/ch26-hardware-workflow.md) |
| 26 周路线图与风险登记表 | [第 27 章](../chapters/ch27-roadmap.md) |

## B.2 提示词模板（第三部分）

| 编号 | 用途 | 位置 |
|---|---|---|
| A / B / C | 补全上下文 / 对着材料做 / 挑刺者 | [第 19 章](../chapters/ch19-ai-overview.md) |
| D1–D3 | 选题：发散 / 类比 / 挑刺 | [第 20 章](../chapters/ch20-ai-for-topic-selection.md) |
| L1–L3 | 文献：结构化抽取 / 阅读陪练 / 缺口复核 | [第 21 章](../chapters/ch21-ai-for-literature.md) |
| C1–C3 | 代码审查 / 生成测试 / 分析复核 | [第 22 章](../chapters/ch22-ai-for-experiments-code-analysis.md) |
| W1–W3 | 翻译润色 / 读者视角检查 / 图注自洽检查 | [第 23 章](../chapters/ch23-ai-for-writing-and-figures.md) |
| S1–S3 | 模拟审稿 / 模拟评委 / 回复信检查 | [第 24 章](../chapters/ch24-ai-for-submission-defense-governance.md) |

## B.3 可运行脚本（`examples/`）

| 脚本 | 做什么 | 章节 |
|---|---|---|
| `wilson_and_power.py` | Wilson 区间、样本量与功效估计 | 第 8、9、11 章 |
| `paired_analysis_demo.py` | 配对数据：McNemar、配对 bootstrap、Holm | 第 11 章 |
| `make_figures_demo.py` | “坏图 vs 好图”示例（合成数据） | 第 12 章 |
| `run_logger.py` | 一次运行一个目录的最小记录器 | 第 10 章 |
| `snowball_openalex.py` | 用 OpenAlex 做前后向引文追踪 | 第 7 章 |
| `verify_refs.py` | 用 Crossref 批量核验 DOI 与题名 | 第 21 章 |
| `ai_code_review_demo.py` | 边界用例暴露 Wald 区间的问题 | 第 22 章 |
| `check_rewrite.py` | 检查 AI 润色是否改动数字/引用/强度词 | 第 23 章 |
| `ai_usage_log.py` | AI 使用记录与声明草稿生成 | 第 24 章 |
| `new_project.py` | 科研项目脚手架（含测试） | 第 25 章 |
| `handeye_synthetic.py` | 手眼标定合成数据实验 | 第 26 章 |
| `rs_capture.py` | RealSense 采集（**未在真机上运行**） | 第 26 章 |
