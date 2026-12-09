---
title: 第 7 章　文献调研：从“读很多”到“读对、读透、读成地图”
date: 2026-12-09
summary: 文献调研的真正目的是三件事：画地图、找缺口、拿基线与指标。本章给出检索、滚雪球、筛选、文献矩阵到缺口陈述的完整流程，并附一个用 OpenAlex 做前后向引文追踪的可运行脚本。
tags: [方法全流程, 文献调研, 滚雪球, 系统综述, 文献矩阵]
---

# 第 7 章　文献调研：从“读很多”到“读对、读透、读成地图”

!!! abstract "本章你会得到什么"
    - 文献调研的三个目标，以及“什么时候可以停”；
    - 从种子论文出发的“滚雪球 + 关键词”双线检索流程；
    - 一张**检索来源地图**（国际 + 国内），每个来源只写我核对过的事实；
    - 入选/排除标准、PRISMA 精神下的轻量记录方法；
    - **文献矩阵**模板与“缺口陈述”三句式；
    - 一个**可运行的 Python 脚本**（OpenAlex），做前向/后向引文追踪，附我在 2026-12-09 实际运行的输出。

## 7.1 文献调研到底为了什么

新手常把文献调研理解成“把相关论文读完”。但相关论文是读不完的，真正需要的是**三个具体产出**：

1. **一张地图**：这个方向有哪几条技术路线、谁是代表、各自的假设和局限（第 3 章的“主张-证据拆解表”就是为这件事服务的）；
2. **一个（或几个）缺口**：现有工作在哪个“对象、场景、条件、指标”上没有回答你关心的问题（第 6 章五刀缩题的反面）；
3. **一套可复用的基线与指标**：做实验时拿谁比、用什么指标、数据在哪（第 9 章直接用）。

如果你读完 30 篇论文，却说不出这三样，那就是“读了很多，没有调研”。

## 7.2 总体流程

```mermaid
flowchart TD
  S["种子论文<br/>(导师给的 / 综述 / 近期顶会)"] --> B["后向追踪<br/>它引用了谁"]
  S --> F["前向追踪<br/>谁引用了它"]
  K["关键词检索<br/>(同义词 + 布尔)"] --> C["候选池"]
  B --> C
  F --> C
  C --> T["题目/摘要筛选<br/>(入选·排除标准)"]
  T --> R["精读<br/>(三遍法, 第 3 章)"]
  R --> M["文献矩阵"]
  M --> G["缺口陈述 + 基线清单"]
  M -. 新关键词/新种子 .-> K
  G --> Q{"新读的论文<br/>还在带来新东西吗？"}
  Q -- 是 --> K
  Q -- 否 --> D["停：写综述 / 开题"]
```

流程里最重要的是两个**回路**：矩阵会给你新的关键词和新的种子；而“停”的判断是看**新读的论文是否还在带来新东西**，不是看读了多少篇。

## 7.3 检索来源地图

下面每一行只写**我在 2026-12-09 打开页面、确认存在且功能如描述的东西**；需要登录或机构订阅的，我标明。国内网络环境下能否直接访问，因地区和网络而异，请自行测试。

| 来源 | 用途 | 我核对到的事实 / 提醒 |
|---|---|---|
| arXiv | 预印本，机器人/ML 的新工作大多先在这里 | 提供 API；官方使用条款要求使用旧版 API（含 OAI-PMH、RSS、arXiv API）时**每三秒不超过一次请求，且一次只用一个连接** [^arxiv-tou]。预印本**未经同行评审**，要按第 3 章的方法看 |
| Semantic Scholar | 论文、引用关系、推荐 | 官方 API 分 Academic Graph（作者、论文、引用、venue 等）、Recommendations、Datasets 三类服务 [^s2]；匿名调用很容易触发 429 限流（我在测试时就遇到了），需要时可申请 key |
| OpenAlex | 开放的学术元数据，适合脚本化 | 帮助中心见 [^openalex]；**我 2026-12-09 的测试请求返回的提示是：无 API key 时共享一个很小的每日额度，可以免费申请 key**（所以批量使用前请先申请） |
| DBLP | 计算机领域论文目录，可按会议/年份浏览 | 网站可访问 [^dblp] |
| OpenReview | ICLR、CoRL（部分年份）、NeurIPS 等的投稿与评审公开页面 | 可以直接看审稿意见，是学习“审稿人怎么想”的好材料（第 15 章） [^openreview] |
| IEEE Xplore / ACM DL | ICRA、IROS、RA-L、T-RO 等机器人主流刊会 | 多需机构订阅；用校园网或学校的访问服务 |
| Google Scholar | 通用学术搜索 | 页面存在 [^gscholar]；**国内能否稳定访问因网络而异，待核实**，不要把你的流程完全建立在它上面 |
| 中国知网 CNKI / 万方 | 中文期刊、学位论文 | 网站存在 [^cnki][^wanfang]；全文通常需要学校订阅。学位论文可用来**学习本专业的开题/章节结构** |
| Papers with Code | 过去常用的“论文 + 代码 + 榜单”入口 | 我访问 paperswithcode.com 时被**重定向到 Hugging Face 的 papers 页面**（huggingface.co/papers/trending）；因此不要再按旧的 Papers with Code 站点去找榜单 [^hfpapers] |
| Connected Papers / ResearchRabbit | 引文图谱的可视化探索 | 网站存在 [^connected][^rabbit]；它们是**发现工具**，不是证据，入选的论文仍要回到原文核对 |

!!! warning "别忘了一个反例：学术会议页面也会不稳定"
    我尝试访问 Robotics: Science and Systems 的论文集站点 roboticsproceedings.org 时连接失败（超时，无响应）；这可能只是我这边的网络问题，所以**待核实**。但这提醒你：**重要论文的 PDF 要自己存一份**（用 Zotero，见第 27 章），不要指望需要时它还在原地。

## 7.4 关键词策略：对象–任务–方法–指标

直接搜“robot grasping”会得到几万篇。把你的问题按**四个槽位**写出来，每个槽位列同义词，再组合：

| 槽位 | 你的问题（示例） | 同义词/相关词（举例，需要你自己扩充） |
|---|---|---|
| 对象/平台 | 带机械臂的四足机器人 | quadruped, legged robot, legged manipulator, mobile manipulation |
| 任务 | 精细抓取 | grasping, grasp detection, fine manipulation, pick-and-place, precise grasp |
| 方法 | 视觉伺服、闭环 | visual servoing, closed-loop, eye-in-hand, wrist camera |
| 指标/问题 | 扰动下的鲁棒性 | disturbance, robustness, base motion, whole-body control |

一个布尔检索式的写法（适用大多数数据库，语法细节以各平台为准）：

```text
(quadruped OR "legged robot" OR "legged manipulator")
AND (grasp* OR manipulat*)
AND (arm OR "mobile manipulation" OR "whole-body")
```

**技巧**：

- **先宽后窄**：先看到有多少结果，再逐步加条件；结果少于 20 篇时，要检查是不是术语用错了；
- **术语不对是最常见的“找不到”原因**：同一件事，不同社区叫法不同（例如机器人学和计算机视觉社区对“grasp pose / grasp detection”的叫法就不完全一致）。读到一篇相关论文时，**把它的标题、摘要、关键词里的术语加入你的词表**；
- **记录检索式与日期**：在检索日志里写下“哪天、哪个库、什么检索式、返回多少条”（7.7 有模板）。这就是系统综述所强调的“可复现的检索”，PRISMA 2020 声明就是为了让系统综述的报告透明而制定的 [^prisma]；你的开题综述不需要那么重，但“记录检索式”这一条值得照做。

## 7.5 滚雪球：沿着引用关系走

Wohlin 在 2014 年的论文《系统文献研究中的滚雪球指南及软件工程中的一次复现》里系统化了“滚雪球”：从一组**起始论文**出发，**后向**（看它们的参考文献）和**前向**（看谁引用了它们）反复迭代，直到不再出现新的相关论文 [^wohlin]。这一方法在“关键词不好定”的方向特别有效。

### 一个可运行的例子

本站仓库里放了一个脚本 [`examples/snowball_openalex.py`](https://github.com/57cx/research-methods-guide/blob/main/examples/snowball_openalex.py)：给定种子论文的 DOI，调用 OpenAlex，列出它引用的论文（后向）和引用它的论文（前向），按被引数排序。核心逻辑只有三步：

```python
# 1) 取种子论文及其参考文献列表
seed = get(f"/works/https://doi.org/{doi}", {"select": "id,title,publication_year,referenced_works"})
# 2) 后向：把参考文献 id 批量查询，按被引数降序
get("/works", {"filter": f"openalex_id:{ids}", "sort": "cited_by_count:desc", "per-page": 10})
# 3) 前向：filter=cites:<种子 id> 取引用它的论文
get("/works", {"filter": f"cites:{sid}", "sort": "cited_by_count:desc", "per-page": 10})
```

我用本书第 3、9 章反复引用的一篇论文（Kress-Gazit 等，*Robot Learning as an Empirical Science*，arXiv:2409.09491）做种子，在 **2026-12-09（Asia/Tokyo）** 运行，得到：它引用了 44 篇；引用它的论文共 61 篇。前向列表里被引靠前的包括（标题原样，被引数为当时 OpenAlex 的数值，**会随时间变化**）：

| 年份 | 被引数 | 标题（OpenAlex 返回） |
|---|---|---|
| 2025 | 572 | Latent Action Pretraining from Videos |
| 2026 | 199 | A careful examination of large behavior models for multitask dexterous manipulation |
| 2026 | 109 | RoboLab: A High-Fidelity Simulation Benchmark for Analysis of Task Generalist Policies |
| 2026 | 70 | A Taxonomy for Evaluating Generalist Robot Manipulation Policies |
| 2026 | 63 | Real-to-Sim Robot Policy Evaluation with Gaussian Splatting Simulation of Soft-Body Interactions |

这个例子说明两件事：**①** 后向列表里混着很多“通用高被引论文”（GPT-4 报告、ImageNet 等），因此**不能只按被引数筛**；**②** 前向列表的价值在于看到**这个领域后来的人在引用它时做了什么**（这里是一批关于“机器人策略评测”的新工作），这些我没有逐篇读过，仅作为“下一轮雪球”的线索，**不代表它们的结论**。

!!! tip "怎么用这个脚本"
    `python examples/snowball_openalex.py 10.48550/arXiv.2409.09491 你的邮箱或api_key`。需要 `pip install requests`。无 key 时额度很小，遇到 429 请稍候重试或申请免费 key。前后向各取前 10 篇只是为了演示；实际调研时请自己改 `per-page`，并**把结果导入文献矩阵而不是只看一眼**。

## 7.6 入选与排除：先写标准，再筛

筛选时最容易的偏差是：**读到什么顺眼选什么**。所以先写标准。示例（针对你的课题，**仅为示范**）：

| 类别 | 标准 |
|---|---|
| 入选 | 近 5–6 年；涉及腿足或移动底盘上的机械臂操作；报告了真实机器人实验；有可比较的成功率类指标 |
| 排除 | 只有仿真且无真实实验（**但保留为“背景”**）；非中英文；没有方法描述的短摘要；无法获取全文 |
| 单独标记 | 综述（作入口）；数据集/基准（作评测）；开源代码齐全的（作基线候选） |

“**保留为背景**”这一类很重要：被排除不等于无价值，只是不进入你的“直接对比”集合。

国内院系的开题要求里常有文献数量的硬性规定。例如北京航空航天大学自动化科学与电气工程学院 2025 年的《研究生学位论文文献综述及开题报告实施细则》规定：开题前须完成文献综述，阅读**近五年文献**的数量硕士不少于 20 篇、博士不少于 40 篇，硕士文献综述字数不少于 10000 字，且综述要“对相关研究现状进行系统的分析、说明，并指出存在的问题或不足，阐述发展趋势并引出拟研究问题” [^buaa]。**这只是一个学院的规定**，你们学院可能不同；但它说明了综述的功能不是罗列，而是**“指出不足 → 引出拟研究问题”**。

## 7.7 三个必备文件：检索日志、文献矩阵、阅读笔记

**① 检索日志**（一张表，一行一次检索）：

| 日期 | 来源 | 检索式 | 过滤条件 | 返回数 | 看了多少 | 新入选 | 备注（新术语） |
|---|---|---|---|---|---|---|---|

**② 文献矩阵**——这是调研的核心产出。每篇入选论文一行，列如下（**示例行为虚构的占位，不对应任何真实论文**）：

| 引用键 | 年份/会议 | 问题设定 | 方法类别 | 硬件平台 | 评测（物体数×次数）| 主要指标与数值 | 对照基线 | 代码/数据 | 局限（论文自述 + 我的判断）| 与我的关系 |
|---|---|---|---|---|---|---|---|---|---|---|
| `示例A` | 20XX/某会议 | 静止台面抓取 | 学习式抓取检测 | 固定臂 | 10 物体×10 次 | 成功率 xx% | 方法 P、Q | 有 | 未测底盘扰动 | 基线候选 |
| `示例B` | 20XX/某期刊 | 腿足 + 臂的全身控制 | 控制 | 四足 + 臂 | 仅仿真 | — | — | 无 | 无真实实验 | 背景 |

**“局限”一列要填两种**：作者自己写的局限，和你通过第 3 章方法看出来的局限，二者往往不同。**“与我的关系”一列**回答：它是基线？是对立面？是背景？是我要引用的工具？

**③ 阅读笔记**：每篇精读论文一页，固定五栏：一句话主张；方法的核心想法；证据（哪个实验支撑哪个主张）；我不相信的地方；我可以借用的东西。Zotero 一类工具可以把笔记和 PDF 绑在一起 [^zotero]。

## 7.8 从矩阵到“缺口陈述”

当矩阵填到 20–30 行后，你应该能**按列排序、按列分组**，看出模式。缺口通常出现在这几种形态：

| 缺口形态 | 矩阵里的信号 | 例句（假设性） |
|---|---|---|
| 条件缺口 | 所有评测都在某一条件下 | “现有抓取评测均在底盘静止时进行，没有评估轻微扰动的影响” |
| 指标缺口 | 只报均值成功率，不报失败模式/区间 | “现有工作不报告失败类型分布，无法判断提升来自何处” |
| 组合缺口 | A、B 各自成熟，没人把它们放一起 | “腕部伺服与腿足平台尚无系统比较” |
| 评测缺口 | 没有统一基准 | “缺少腿足移动操作的小物体精细抓取评测协议” |
| 矛盾缺口 | 不同论文结论冲突 | “关于 X 是否有助于 Y，已有结论不一致” |

**缺口陈述三句式**（写进开题报告的“研究现状”结尾，第 16 章会再用）：

1. **已知**：现有工作（引用 3–5 篇代表作）已经做到 ……；
2. **未知**：但在 ____ 条件/指标/组合下，尚缺乏 ……（要具体到能被检验）；
3. **本文**：因此本文拟 ……（对应第 8 章的研究问题）。

!!! danger "常见的虚假缺口"
    “没有人把 X 用在 Y 上”本身**不是**缺口——可能因为 X 不适合 Y，也可能是你的检索不完整。缺口必须配一个**“为什么这个空白值得填”**的理由（对应 Heilmeier 第 4 问，第 6 章）。

## 7.9 什么时候可以停

停止的信号（经验法则，并非定理）：

1. 连续读 5 篇新论文，**没有出现新的方法类别或新的评测设置**；
2. 新论文的参考文献里**大部分你已经见过**；
3. 你能用 10 分钟向别人讲清“领域地图 + 缺口 + 基线”，并且被导师/学长追问时不慌。

但要记住：**调研不会真的结束**。投稿前、答辩前都要再检索一次，因为这个方向每个月都有新论文。养成“每两周看一次 arXiv 新文 + 设置引文提醒”的习惯，比一次性突击更有效。

## 7.10 文献调研中的诚信与风险

- **引用你读过的，而不是你搜到的**：只读了摘要就引用其结论，是常见错误；
- **二手引用要标注**：如果你只是通过综述了解到某论文的观点，要么去读原文，要么注明“转引自”；
- **预印本与已发表版本可能不同**：引用时优先引用正式版本，并核对关键数字；
- **撤稿与争议**：Retraction Watch 提供撤稿数据库 [^rw]，PubPeer 提供对已发表论文的公开讨论 [^pubpeer]；遇到你要依赖的关键论文，花一分钟查一下是个好习惯；
- **AI 工具**：用 AI 帮你找论文很方便，但**幻觉出来的“论文”必须通过 DOI/arXiv 号核实**——第 21 章专讲。

## 7.11 本章清单

- [ ] 我写下了本次调研要产出的三样东西（地图/缺口/基线）；
- [ ] 有 2–5 篇种子论文，并做了前后向追踪；
- [ ] 关键词按“对象–任务–方法–指标”四槽位展开，并随阅读更新词表；
- [ ] 有检索日志（日期、来源、检索式、数量）；
- [ ] 入选/排除标准先写后用；
- [ ] 文献矩阵至少 20 行，含“局限”和“与我的关系”两列；
- [ ] 能写出三句式缺口陈述，并附“为什么值得填”；
- [ ] 查了关键论文是否有撤稿/争议；
- [ ] 所有引用的论文我都亲自打开过。

## 参考与延伸阅读

[^arxiv-tou]: arXiv, *Terms of Use for arXiv APIs*：<https://info.arxiv.org/help/api/tou.html>；API 说明：<https://info.arxiv.org/help/api/index.html>。
[^s2]: Semantic Scholar API 概览：<https://www.semanticscholar.org/product/api>；API 文档：<https://api.semanticscholar.org/api-docs/>。
[^openalex]: OpenAlex 帮助中心：<https://help.openalex.org/>（原 docs.openalex.org 现重定向至此）。
[^dblp]: DBLP：<https://dblp.org/>。
[^openreview]: OpenReview：<https://openreview.net/>。
[^gscholar]: Google Scholar：<https://scholar.google.com/>（国内访问情况**待核实**）。
[^cnki]: 中国知网：<https://www.cnki.net/>。
[^wanfang]: 万方数据：<https://www.wanfangdata.com.cn/>。
[^hfpapers]: Hugging Face Papers：<https://huggingface.co/papers>（paperswithcode.com 在 2026-12-09 被重定向到 <https://huggingface.co/papers/trending>）。
[^connected]: Connected Papers：<https://www.connectedpapers.com/>。
[^rabbit]: ResearchRabbit：<https://www.researchrabbit.ai/>。
[^prisma]: M. J. Page 等，*The PRISMA 2020 statement: an updated guideline for reporting systematic reviews*, BMJ 372:n71 (2021)：<https://doi.org/10.1136/bmj.n71>；官网：<https://www.prisma-statement.org/prisma-2020>。
[^wohlin]: C. Wohlin, *Guidelines for snowballing in systematic literature studies and a replication in software engineering*, EASE 2014：<https://doi.org/10.1145/2601248.2601268>（出版商网站对自动访问返回 403，我通过 Crossref 核对了题名、年份与作者）。
[^buaa]: 北京航空航天大学自动化科学与电气工程学院，《研究生学位论文文献综述及开题报告实施细则》（北航自动化研字〔2025〕4 号）：<https://dept3.buaa.edu.cn/__local/2/70/8B/B63CA9E8B83EF6569F27F9CA277_E559CAB5_11A5D3.pdf>。
[^zotero]: Zotero 文档：<https://www.zotero.org/support/>。
[^rw]: Retraction Watch：<https://retractionwatch.com/>；撤稿数据库：<https://retractiondatabase.org/>。
[^pubpeer]: PubPeer：<https://pubpeer.com/>。

**延伸阅读**

- S. Keshav, *How to Read a Paper*（见第 3 章）；
- Kress-Gazit 等，*Robot Learning as an Empirical Science*（本章脚本的种子论文）：<https://arxiv.org/abs/2409.09491>。
