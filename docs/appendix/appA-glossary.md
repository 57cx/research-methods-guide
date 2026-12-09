---
title: 附录 A　术语表（中英对照）
date: 2026-12-09
summary: 全书用到的科研方法、统计、机器人与 AI 相关术语的中英对照与一句话解释，便于阅读英文论文与写作。
tags: [附录, 术语表]
---

# 附录 A　术语表（中英对照）

> 一句话解释只为“看懂本书”，不是严格定义；严格定义请查教材或原始文献。按主题分组，组内按出现的大致顺序排列。

## A.1 科研方法

| 中文 | English | 一句话解释 |
|---|---|---|
| 研究问题 | research question | 一个可以被证据回答的问题（第 8 章） |
| 假设 | hypothesis | 对答案的可检验、可证伪的猜测 |
| 可证伪性 | falsifiability | 存在一种可能的观察，会表明命题为假 |
| 研究缺口 | research gap | 现有工作没有回答、而你认为值得回答的问题（第 7 章） |
| 基线 | baseline | 用来比较的参照方法，应当公平、强度合理 |
| 消融实验 | ablation study | 逐个移除/替换方法的组成部分，看每一部分的贡献 |
| 对照 | control | 除被研究因素外其他条件保持一致的比较对象 |
| 混杂因素 | confounder | 同时影响自变量和结果、使因果判断失真的因素 |
| 可复现性 | reproducibility | 他人（或未来的你）用相同的数据和代码得到相同结果 |
| 预注册 | preregistration | 在看数据之前公开写下假设与分析计划 |
| 探索性分析 | exploratory analysis | 为发现想法而看数据；结论需要新数据确认 |
| 验证性分析 | confirmatory analysis | 按事先计划检验假设 |
| 贡献 | contribution | 你的工作相对已有工作新增了什么（第 14 章） |
| 主张—证据矩阵 | claim–evidence matrix | 列出每个主张及其对应实验/证据的表 |
| 文献矩阵 | literature matrix | 把文献按维度结构化整理的表（第 7 章） |
| 滚雪球 | snowballing | 沿引用和被引关系扩展文献（第 7 章） |
| 同行评审 | peer review | 同领域专家对稿件质量的匿名评审 |
| 预印本 | preprint | 未经同行评审、先在平台公开的稿件 |
| 学术不端 | research misconduct | 伪造、篡改、抄袭等行为（第 4 章） |
| 开题报告 | thesis proposal | 学位论文研究计划的汇报与评审（第 16 章） |
| 盲审 | blind review | 评阅人不知道作者身份的论文评审 |

## A.2 统计与实验

| 中文 | English | 一句话解释 |
|---|---|---|
| 成功率 | success rate | 成功次数除以总次数，需要事先定义“成功”（第 8 章） |
| 置信区间 | confidence interval | 对参数的区间估计，反映不确定性 |
| Wilson 区间 | Wilson score interval | 比例的置信区间，小样本下优于正态近似（第 11、22 章） |
| 配对设计 | paired design | 同一批对象/场景上比较两个方法 |
| McNemar 检验 | McNemar's test | 配对二分类结果的检验（第 11 章） |
| 自助法 | bootstrap | 通过有放回重抽样估计不确定性 |
| 多重比较 | multiple comparisons | 做很多检验时假阳性会累积 |
| Holm 校正 | Holm correction | 控制多重比较错误率的逐步方法 |
| 效应量 | effect size | 差异有多大（而不只是“是否显著”） |
| 统计功效 | statistical power | 真有效应时能检测到它的概率（第 9 章） |
| p 值 | p-value | 在零假设成立时，观察到当前或更极端数据的概率；不是“假设为真的概率” |
| 随机种子 | random seed | 固定伪随机数序列以便复现 |
| 随机化 | randomization | 用随机方式分配条件/顺序，减少系统性偏差 |
| 数据泄漏 | data leakage | 测试信息以某种方式进入了训练过程 |

## A.3 写作与投稿

| 中文 | English | 一句话解释 |
|---|---|---|
| 故事线 | storyline | 从问题到结论的论证链条（第 14 章） |
| 闭环 | closed loop | 结论回答了开头提出的问题，且证据覆盖主张 |
| 回复信 | rebuttal / response letter | 对审稿意见逐条回应的文档（第 15 章） |
| 一稿多投 | dual submission | 同一工作同时投多个会议/期刊，通常被禁止 |
| 匿名投稿 | double-blind submission | 作者与审稿人互相不知道对方身份 |
| 局限性 | limitations | 工作的边界与未解决的问题（诚实陈述是加分项） |
| 语言润色 | language editing | 只改表达，不改内容 |

## A.4 机器人与感知

| 中文 | English | 一句话解释 |
|---|---|---|
| 四足机器人 | quadruped robot | 有四条腿的移动机器人 |
| 移动操作 | mobile manipulation | 移动底盘与机械臂协同完成操作任务 |
| 末端执行器 | end-effector | 机械臂末端（夹爪或手） |
| 手眼标定 | hand–eye calibration | 求相机与机械臂末端（或基座）的相对位姿（第 26 章） |
| 眼在手上 | eye-in-hand | 相机装在机械臂末端 |
| 眼在手外 | eye-to-hand | 相机固定在机械臂外 |
| 视觉伺服 | visual servoing | 用视觉反馈闭环控制机器人运动 |
| 位姿 | pose | 位置与朝向 |
| 6 自由度抓取 | 6-DoF grasping | 在三维空间中预测抓取的位置与姿态 |
| 点云 | point cloud | 三维点的集合 |
| 深度相机 | depth camera | 能输出每个像素距离的相机 |
| 仿真到真机 | sim-to-real | 把仿真中开发的方法迁移到真实机器人 |
| 模仿学习 | imitation learning | 从示范数据学习策略 |
| 动作分块 | action chunking | 一次预测一段连续动作而不是单步动作 |
| 扩散策略 | diffusion policy | 用扩散模型生成动作序列的策略 |
| 视觉—语言—动作模型 | VLA (vision-language-action) | 以图像和语言为输入、输出动作的模型 |
| 急停 | emergency stop (e-stop) | 立即切断/停止运动的安全装置 |
| 录制包 | bag / MCAP | 机器人话题数据的记录文件（第 10、26 章） |

## A.5 AI 与工具

| 中文 | English | 一句话解释 |
|---|---|---|
| 大语言模型 | large language model (LLM) | 在大规模文本上训练的生成式模型 |
| 幻觉 | hallucination | 模型生成了不符合输入或事实的内容（第 19 章） |
| 检索增强生成 | retrieval-augmented generation (RAG) | 先检索相关资料，再基于资料生成回答 |
| 提示词 | prompt | 给模型的指令与上下文 |
| 智能体 / 代理 | agent | 能调用工具、多步执行任务的模型系统 |
| 回译 | back-translation | 把译文再译回原语言，检查意思是否漂移（第 23 章） |
| 披露 / 声明 | disclosure / statement | 如实说明 AI 的使用方式（第 4、24 章） |
| 本地部署 | local deployment | 在自己的机器上运行模型，数据不出本机 |
| 依赖锁定 | dependency lock | 记录依赖的精确版本以便复现（第 25 章） |
| 版本控制 | version control | 记录代码变化历史的系统，如 Git |
