---
title: 科研方法与 AI 工具链
date: 2026-12-10
summary: 写给工科研究生的中文科研指南：科研思想、从选题到答辩的全流程方法、每个阶段怎么用 AI（含风险与规范）、四足+机械臂方向的工具链与路线图，以及一份可搜索的工具清单。
tags: [首页]
---

# 科研方法与 AI 工具链

> 一本写给工科研究生的中文科研指南。**怎么做好科研，怎么用 AI 把科研做得更好——并且不踩学术规范的线。**

这份指南是为一位研二的工科同学（方向：四足机器人 + 机械臂的精细抓取）写的，所以举的例子常来自**移动操作与抓取**；但方法本身适用于大多数做实验的工科方向。

```mermaid
flowchart LR
  A["第一部分<br/>科研思想"] --> B["第二部分<br/>方法全流程"]
  B --> C["第三部分<br/>AI 辅助科研"]
  C --> D["第四部分<br/>工具链实战"]
  B -.-> E["案例研究<br/>把论文讲成闭环"]
  C -.-> F["工具情报<br/>可搜索清单"]
```

## 从哪里开始

- **第一次来**：先读[阅读指南](guide.md)。
- **刚进组、还没有方向**：读[第 1 章](chapters/ch01-what-is-research.md)（科研是什么）、[第 2 章](chapters/ch02-good-problems-and-taste.md)（好问题与品味）、[第 3 章](chapters/ch03-critical-reading-and-thinking.md)（批判性阅读），并按[第 25 章](chapters/ch25-toolchain-foundation.md)搭好项目底座。
- **马上要开题**：读第 6 章（选题与缩题）、第 7 章（文献调研）、第 8 章（问题与假设）、[第 16 章](chapters/ch16-thesis-proposal.md)（开题报告）。
- **设计和执行实验**：读[第 9 章](chapters/ch09-experiment-design.md)（实验设计）、[第 10 章](chapters/ch10-execution-logging-reproducibility.md)（记录与可复现）、[第 26 章](chapters/ch26-hardware-workflow.md)（GO2 / PiPER / RealSense 工作流）。
- **要写论文**：读第 11 章（统计）、[第 12 章](chapters/ch12-scientific-figures.md)（画图）、第 13 章（论文写作）和第 14 章（如何讲好一篇论文），再看[案例研究](case-study/index.md)。
- **想用 AI**：先读第 4 章的规范和[第 19 章](chapters/ch19-ai-overview.md)（总论），再看你所在阶段对应的章（第 20–24 章）。
- **时间紧、进度落后**：读[第 18 章](chapters/ch18-time-and-advisor.md)（时间与导师，含延期的早期信号）和第 5 章（心态与节奏）。
- **找工具**：直接去[工具情报](tools/index.md)。
- **备答辩**：[附录 E 问题库](appendix/appE-qa-bank.md)；**做统计**：[附录 F 速查](appendix/appF-stats-cheatsheet.md)；**查术语/模板/文献**：[附录 A](appendix/appA-glossary.md) / [B](appendix/appB-templates-index.md) / [C](appendix/appC-references.md)。

完整的“按阶段阅读”表见[第 27 章 27.17 节](chapters/ch27-roadmap.md)。

## 规模

27 章正文约 22.2 万字（按汉字计），另有 6 个附录：术语表 106 条、模板与脚本索引、参考文献汇总 220 条、待核实清单、开题与答辩问题库、统计速查；工具情报 248 项（其中 219 项为 GitHub 项目，附实时 Star 与最近推送；29 项为非 GitHub 来源）；每章配有 Mermaid 图、清单、常见错误表、示例和逐条核对过的参考文献；可运行的 Python 脚本 36 个，放在仓库 `examples/`。

## 三个承诺

1. **不编造**。每个引用的法规、论文、工具都给出我核对过的链接；做不到的写“待核实”。
2. **区分事实与示例**。书里的数字示例会明确标成假设。
3. **讲为什么，不只讲怎么做**。每个方法都说明它防的是哪种错误。

## 更新

内容日期：2026-12-10（东京时间）。站点由 MkDocs Material 构建，工具数据每周通过 GitHub API 自动刷新。
