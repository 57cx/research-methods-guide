# 诊断报告：DiffRisk-Grasp 初稿的问题出在哪里

> 本页是案例研究的第一部分。被诊断的对象是 han 的初稿 *DiffRisk-Grasp: Uncertainty-Aware Probabilistic Gripper-Shell Risk Fields for 6-DoF Grasping Across Opaque, Cross-Sensor, and Transparent Scenes*（6 页，IEEE 双栏，匿名稿）。下文引用的原文都标了**页码**（p1–p6），方便对照 PDF。
>
> 先说清楚：这份初稿的**工作量和实验素养其实不错**：有数据量匹配的对照（Fair Multi-Sensor）、参数量匹配的对照（DINOv2-RGB）、按场景分组的 Wilcoxon 检验，还有一个很有价值的“碰撞解剖”发现。问题主要不在“做得少”，而在**讲法**：故事没有闭环，主张和证据对不上，读者（审稿人）看不出哪件事最重要。好消息是：这类问题大部分靠重写就能解决，少部分要补实验。

## 0. 一句话结论

初稿把**一个很强的发现**（“透明场景下 94% 的碰撞都牵涉外侧手指，而现有抓取头根本不看这里”）埋在了**四个模块、三种场景、近 60 个数字**里。重写的核心是：**让这个发现成为全文的问题起点，让方法只回答这一个问题，让每个实验只证明一个主张，最后在结论里回答开头的问题。**

## 1. 用“闭环”检查整篇论文

一篇论文的故事是一个闭环：**问题 → 缺口 → 洞见 → 方法 → 证据 → 局限 → 回到问题**。每一环都要能在正文里指到具体位置，而且前后能接上。

```mermaid
flowchart LR
  P[问题<br/>真实部署中深度会坏] --> G[缺口<br/>现有方法缺了什么]
  G --> I[洞见<br/>我们看到了别人没看到的什么]
  I --> M[方法<br/>由洞见直接推出的设计]
  M --> E[证据<br/>每个主张一个实验]
  E --> L[局限<br/>哪里不成立]
  L --> P
```

| 环节 | 初稿里是什么 | 断在哪里 |
|---|---|---|
| 问题 | 跨传感器掉点 + 透明物体碰撞（p1） | 同时讲三类场景（不透明/跨传感器/透明），读者不知道主问题是哪个 |
| 缺口 | “两个耦合的物理瓶颈”（p1）：传感器偏移、碰撞检测解耦 | 两个瓶颈对应的是两套不同的方案，缺口没有收敛成**一个** |
| 洞见 | 94.43% 的碰撞牵涉外指（p1, p4） | 有，而且很强，但被写成“we prove”的附带数据，没有成为方法的出发点 |
| 方法 | 四个阶段、七八个命名模块（p2–p3） | 只有 Stage 3 直接回应洞见；Stage 1/2/4 与“外指盲区”的关系没有交代 |
| 证据 | 大量数字（p4–p6） | 主张与证据错位：标题性的提升数字混入了训练数据、过滤器的差异（见 §3.B） |
| 局限 | 有（p5–p6），只写了真机、静态夹爪、速度 | 漏掉最大的失败：L515 上透明碰撞率仍 > 90%，反被写成“2.87× 提升” |
| 回到问题 | 结论（p6）重复摘要中的主张 | 没有回答“失败从哪里来、我们解决了多少、还剩多少” |

## 2. 最重要的 5 个问题

1. **故事没有主线，最强的发现被埋没。** 标题和摘要同时承诺三类场景、四个组件（p1），而全文最有说服力的发现（外指碰撞占 94.43%）只是摘要中间的一句。审稿人读完摘要记不住你做了什么。
2. **标题性数字与真实贡献错位。** “Azure Kinect 上 +9.81 pp”（p1 摘要）是拿多传感器训练的模型和**只用 RealSense 训练**的官方模型比；换成同训练数据的对照（Fair MS，40.76%）是 +4.11 pp，换成参数量匹配的对照（DINOv2-RGB，43.23%）只有 **+1.64 pp**。RealSense 上的“+1.26 pp”也混入了过滤器的变化，同一过滤器下只有 +0.76 pp，而不加过滤时（47.64%）其实**低于**官方模型（48.50%）。
3. **过度断言。** “we prove”“exact Pareto optimum”“calibrated collision prediction”“beats all published SOTA”（p1, p2, p5）都超出了证据：相关统计不等于因果证明；K=12 与 K=16 只差 0.01 pp；AUROC 0.69、ECE 0.175 谈不上“已校准”；只和 EconomicGrasp 一个检测器比，而且是在 9 个场景的子集上。
4. **关键实验缺失。** 没有真机（han 手上有 PiPER + D435i/D405）；没有“深度补全 + 检测器”这个审稿人第一个会问的基线；方法里七八个模块大多没有消融；没有训练随机种子方差；超参数 K 在测试集上扫描选定。
5. **数字与排版的硬伤。** 正文中 Kinect 各划分的提升（+7.84/+16.48/+5.96，p4）用表 I 的数字算不出来；表 III 第一行的标签与数字来源不符（p6）；式 (10) 在 τ=0 时与 OR 门逻辑等价，但两者结果不同（p3, p5）；式 (2)(5) 重叠、式 (3)(4)(8) 和表 III 跨栏溢出（p3, p6）；参考文献 [11][12][17] 有错。

## 3. 逐条诊断

每条的格式是：**原文（页码）→ 问题 → 为什么是问题 → 怎么改**。

### A. 故事与闭环

#### A1. 三个场景、四个组件，没有一条主线
- **原文**（p1 标题）：“…Gripper-Shell Risk Fields for 6-DoF Grasping **Across Opaque, Cross-Sensor, and Transparent Scenes**”；（p1 摘要）“DiffRisk-Grasp **couples four components** into a single probabilistic pipeline: (1)… (2)… (3)… and (4)…”
- **问题**：标题列了三类场景，摘要列了四个组件，每个组件后面跟着毫秒数和百分比。
- **为什么**：审稿人读摘要只想知道三件事：你解决什么问题、核心想法是什么、证据有多强。四个并列组件会让人觉得是“工程堆叠”（RA-L 审稿中常见的负面评价是 *incremental combination of existing modules*）。
- **怎么改**：选一个**主问题**（深度退化下的碰撞，透明物体是最极端的情形），一个**核心方法**（夹爪外壳的不确定性碰撞风险场），其余组件降级为“使它可用的支撑部件”或实现细节。见 [新故事线与大纲](outline.md)。

#### A2. 最强的发现没有成为问题的起点
- **原文**（p1 摘要）：“Through exact part-level conditional collision anatomy across 40,000 proposals… **we prove that 94.43% of all collisions (96.60% on transparent objects) involve the outer gripper fingers** because standard grasp heads inspect only the inner closing cylinder.”
- **问题**：这句话是全文最有价值的“洞见”，但它出现在摘要第 4 句、引言的缺口第 2 条里，正文要到 p4 IV-D 的末尾才给出完整数据，而且是在“实验”一节里。
- **为什么**：好论文的引言通常围绕一个“意外的观察”展开：先让读者看到问题出在哪里，方法就顺理成章。现在读者先看到方法，最后才看到动机。
- **怎么改**：把碰撞解剖提前为独立的一节“Problem Setup and Collision Anatomy”（新稿 Sec. III），配一张图（新稿 Fig. 1），并在引言第二段用一个问句引出：“*Where do these failures come from?*”

#### A3. 结论没有回到问题
- **原文**（p6）：“We presented DiffRisk-Grasp, a unified risk-driven 6-DoF grasping framework that embeds… outperforms official EconomicGrasp, Fair Multi-Sensor EconomicGrasp, and parameter-matched DINOv2-RGB… achieves 9.00 FPS…”
- **问题**：结论是摘要的复述，只列“赢了谁”。
- **为什么**：闭环的最后一环是**回答开头的问题**：失败从哪里来？我们的方法消掉了多少？剩下的失败说明了什么？
- **怎么改**：新稿结论的写法：“We asked where… and found… Making that part visible… reduces… The remaining failure on near-total depth loss marks the boundary of this approach.”

### B. 主张与证据错位

#### B1. “Kinect +9.81 pp”主要来自训练数据，而不是方法
- **原文**（p1）：“…and by **+9.81 pp on Azure Kinect** (44.87% vs. 35.06%, +4.11 pp over Fair Multi-Sensor EconomicGrasp, +1.64 pp over parameter-matched DINOv2-RGB)”；（p1 引言）“deploying the same weights across heterogeneous depth sensors… AP on Azure Kinect collapses from 48.50% to 35.06%”。
- **问题**：35.06% 是**只用 RealSense 训练**的官方权重在 Kinect 上的结果，而 DiffRisk 用的是 RealSense+Kinect 数据。仅仅加入 Kinect 训练数据，EconomicGrasp 就从 35.06% 升到 40.76%（表 I, p5）。
- **为什么**：审稿人会立刻发现这个比较不公平，然后开始怀疑其他数字。讽刺的是，你**已经做了**正确的对照（Fair MS、DINOv2-RGB），只是没把它放在标题位置。
- **怎么改**：把“同数据、同参数量”的对照作为主比较，诚实地写成 +1.65 pp（Raw-MFCD 下 44.88 vs 43.23）。把三种效应（训练数据 / 额外图像特征 / 本文组件）拆开讲，见新稿表 II 及其正文。这样数字变小了，**可信度却大幅上升**。

#### B2. RealSense 上的“+1.26 pp”混入了过滤器
- **原文**（p1）：“DiffRisk-Grasp outperforms official EconomicGrasp by +1.26 pp on RealSense (49.76% vs. 48.50%, 20.93% Coll; 49.26% under identical Raw-MFCD)”。
- **问题**：49.76% 用的是作者自己的 Soft-DF-Risk 门控，48.50% 用的是 Raw-MFCD；同一过滤器下是 +0.76 pp。不加过滤时 DiffRisk 是 47.64%，**低于**官方的 48.50%。
- **怎么改**：主表按“过滤器”分组，每组内只比网络（新稿表 I/II 的做法），并在正文里主动说明“无过滤时 AP 与受控基线持平，但碰撞率更高，过滤器在不透明场景仍然有用”。主动承认弱点，比被审稿人揭穿好得多。

#### B3. 透明场景“−26.00 pp”同样混了过滤器
- **原文**（p1）：“DiffRisk-Grasp slashes D435 transparent collision to 29.78% (**−26.00 pp vs. EconomicGrasp+Raw-MFCD**, −20.80 pp vs. fair-control EconomicGrasp+DF-MFCD…)”。
- **怎么改**：最干净的比较是**同一过滤器 DF-MFCD 下只换网络**：TColl 50.58% → 31.33%（表 II, p6）。新稿摘要用的就是这一对（“from 51% to 31% under the same collision filter”）。

#### B4. “we prove … because …”：相关不是因果
- **原文**（p1）：“we **prove** that 94.43% of all collisions… involve the outer gripper fingers **because** standard grasp heads inspect only the inner closing cylinder”；（p2 相关工作）“However, **all of these detectors inspect only the inner grasp cylinder** and delegate collision avoidance to a decoupled post-hoc binary filter”。
- **问题**：（1）统计占比是描述，不是证明；“because”是因果解释，需要额外证据。（2）外指体积大、位于闭合方向两侧，就算抓取是随机的，外指的碰撞占比可能本来就高，所以缺一个**几何基线**。（3）GraspNet-1Billion 的训练标签本身就经过碰撞检查，检测器在干净几何上**隐式地**学过避碰，“blind”说得太绝对；Contact-GraspNet 等方法并不使用“圆柱分组”。
- **怎么改**：措辞改为“we find… This points to a structural blind spot”；补一个几何基线（[补实验 E6](experiments-todo.md)）；相关工作里准确描述“标签经过碰撞过滤、测试时依赖 MFCD”。

#### B5. “Official 9-Scene”与“beats all published SOTA”
- **原文**（p4）：“Table I and Fig. 1 report official GraspNetEval results across 9 stratified test scenes (100,110,...,180…)”；（p5 表 I 标题）“DIFFRISK-GRASP **BEATS ALL PUBLISHED SOTA** AND FAIR BASELINES ON BOTH CAMERAS”。
- **问题**：官方测试集是 90 个场景（100–189），每个划分 30 个；这里只用了 9 个（每个划分 3 个）。“official”指的只是评测代码。“all published SOTA”实际上只有 EconomicGrasp 一个。
- **为什么**：审稿人会拿你的数字和 EconomicGrasp 论文里的全测试集数字比，对不上就会质疑；“beats all SOTA”是 RA-L 审稿人最反感的措辞之一。
- **怎么改**：如实写“nine test scenes … numbers are not directly comparable to published full-test-set results”，并补全测试集（E5）。表标题只描述设置，不下结论。

#### B6. “calibrated collision prediction”
- **原文**（p5）：“our Stage 3 voxel-normalized Gaussian collision probability Pcol(g) achieves **calibrated collision prediction** … AUROC = 0.6948, ECE = 0.1750”。
- **问题**：AUROC 0.69 只是“有一定区分力”，ECE 0.175 意味着平均概率偏差 17.5 个百分点。
- **怎么改**：改为“a useful but imperfect predictor, and far better calibrated than the raw consistency signal (ECE 0.4591)”，并补可靠性图与温度缩放基线（E12）。

#### B7. “exact Pareto optimum”与测试集调参
- **原文**（p5）：“Sweeping Kang ∈ {4, 8, 12, 16} confirms Kang = 12 as the **exact Pareto optimum** (… K = 12: 25.29% / 40.67%; K = 16: 25.30% / 40.65%…)”。
- **问题**：K=12 与 K=16 的差是 0.01–0.02 pp，远小于任何随机波动；而且这个扫描是在**测试集**（TransCG）上做的，这在方法学上等于用测试集选模型。
- **怎么改**：写成“matters little between 8 and 16; we keep K=12 to match EconomicGrasp”，并说明这是敏感性分析而非模型选择；超参数改在验证场景上选（E8）。

#### B8. 消融选择性报告，“2×2 factorial”名不副实
- **原文**（p5）：“Removing angle_mod increases NoCD Coll by +0.40 pp and Soft-DF TransColl by +0.57 pp.”
- **问题**：表 III（p6）显示去掉 angle_mod 后，NoCD TColl **降低**（36.28 → 35.95），CF-Trans **升高**（40.67 → 41.12），也就是说有两个指标**变好了**，正文只报告了变差的两个。另外，表里是“一次去掉一个”的消融，不是 2×2 析因设计。
- **为什么**：选择性报告一旦被发现，整篇论文的可信度都会受损。
- **怎么改**：如实写“mixed results”（新稿 Q4 段落），并把命名改成 “ablations”。

#### B9. “zero transparent training data”的范围
- **原文**（p2）：“DiffRisk-Grasp uses a single-view frozen foundation prior (Depth-Anything-V2-Small)… requiring **zero transparent training data**”。
- **问题**：冻结的单目深度先验本身是在大规模数据上训练的，其中是否含透明物体并不由你控制。
- **怎么改**：限定为“no transparent-object labels and no synthetic depth corruption **in our training**”。

#### B10. L515 的失败被包装成成功
- **原文**（p4）：“On the extreme L515 solid-state LiDAR sensor, DiffRisk-Grasp cuts overall collision by −15.25 pp … and achieves **2.87× valid transparent grasps** (1.68% → 4.82%)”。
- **问题**：4.82% 的有效透明抓取、90.84% 的透明碰撞率（表 II），说明在 L515 上方法基本失效。“2.87×”是在极小的基数上算倍数。
- **怎么改**：单列为“L515 remains a failure case”，并把它写进局限与结论，作为“方法边界”的证据：深度几乎完全缺失时，没有可以“膨胀”的几何。这反而**加强**了故事的闭环。

### C. 数字一致性

| # | 原文（页码） | 问题 | 处理 |
|---|---|---|---|
| C1 | “Seen +7.84, Similar +16.48, Novel +5.96 pp on Kinect”（p4） | 用表 I 算不出来：例如 Similar 应为 53.48−37.14=16.34（或 53.51−37.14=16.37） | 新稿标【待核实】，核对后再写 |
| C2 | 表 III 第一行“Official EG + DF-MFCD*”，NoCD 列为 45.36 / 55.91（p6） | 45.36 / 55.91 是 EG **不加过滤**的解剖数据（p4），与 DF-MFCD 无关；且表 III 的 NoCD 用的是逐帧平均，解剖用的是 top-200 计数 | 拆成两行并注明协议 |
| C3 | 摘要“cuts transparent collision by −22.59 pp (55.91% → 33.32%)”（p1）与表 II 的 NoCD TColl 36.28% | 两个“透明碰撞率”来自两个协议，在摘要里混用 | 统一协议（E10），摘要只用一个协议的数字 |
| C4 | +1.25/+1.26、+9.81/+9.82、+4.11/+4.12、“44.87–44.88%”（p1, p4, 图 1） | 同一个比较给出不同的值（因为在 Raw-MFCD 与 Soft-DF 两行之间来回切换） | 每个比较固定一对行 |
| C5 | 式 (10)：τ_soft = 0.0（p3）；审计“τ = 0.01”（p5） | IoU 非负时，IoU_raw + IoU_lift > 0 与“任一 > 0”等价，即与 DF-MFCD（OR）相同，但表 II 中两者结果不同 | 必须说明实际实现的阈值和 IoU 定义 |
| C6 | “AUROC≤50mm = 0.813 / 0.8133”、“0.0000 / 0.00000 spread”（p1, p2, p4） | 同一数字的精度不一致；4–5 位小数没有意义 | 统一精度：百分比保留两位，AUROC 保留两到三位 |

### D. 实验设计

- **D1 没有真机。** 原文（p5）：“closed-loop tabletop manipulation of real transparent glassware on a physical robot arm (e.g., Piper with wrist-mounted D435) remains the primary next-phase deployment step”。对 RA-L/ICRA 的抓取论文，真机闭环几乎是必需的；你已经有 PiPER 和 D435i/D405，这是**投稿前最高优先级**的补实验（E1）。
- **D2 缺少审稿人第一个会问的基线。** “先用深度补全修好透明物体的深度，再用 EconomicGrasp 抓”。你在相关工作里批评了 ClearGrasp/TransCG（p1–p2），却没有和它们比（E2）。另外 EconomicGrasp + 你的 Soft-DF 门控这一格缺失，所以“网络 vs. 门控”的贡献没有完全拆开（E7）。
- **D3 模块多、消融少。** 原文提到的 RW-CylinderGroup、5-token clearance head、“5-point contact-space RGB-prior refinement head”、“pruning redundant graspable-stage FiLM gates”（p2–p3）都没有消融；两个核心设计原则（“膨胀而不是抹掉”“数表面而不是数点”）只在单元测试里验证，没有在完整模型中验证（E3）。
- **D4 统计。** 值得保留的好做法：按场景分组的配对 Wilcoxon（p6 表 II 标题）。缺的是：训练随机种子方差（所有 < 1 pp 的差距都需要它）；GraspNet 每个划分只有 3 个场景；多重比较没有校正（E4）。
- **D5 测试集调参。** K 的扫描、门控阈值、各种 σ 都没有说明是在哪个集合上选的（E8）；TransCG 的 10 个场景如何选出也没说明（E9）。
- **D6 指标没有定义。** CF-All、CF-Trans、TColl 在正文中没有定义；而且 CF-All ≠ 100 − Coll（例如 NoCD：70.28 vs 74.71），读者无法理解（E10）。
- **D7 速度的叙述。** “running end-to-end at 9.00 FPS”（p1）被当作优点，但基线 EconomicGrasp + Raw-MFCD 是 19.2 FPS（表 II），慢了一半；“8.64× faster”的对照是作者自己实现的“全局点扫描”，属于弱对照（E11）。
- **D8 仿真闭环。** 原文（p5）只和 Fair MS 比，没说用的是哪个变体、成功判据是什么（E13）。

### E. 标题、摘要、引言、相关工作、参考文献

- **E1 标题**（p1）：22 个词，含三个场景和一串修饰语（Uncertainty-Aware Probabilistic Gripper-Shell Risk Fields）。IEEE 建议标题“specific, concise, and descriptive”。新标题把**发现**放进标题：*Beyond the Closing Region: …*，见 [改前/改后](comparison.md)。
- **E2 摘要**（p1）：约 **379 个词、约 58 个数字**，还含符号（r_cons、P_col、L_risk）、代码名（Raw-MFCD、NoCD）和数据划分（0000--0089）。RA-L 作者须知要求摘要**不超过 200 词**（[RA-L Information for Authors, 2023-10 版](https://ieeexplore.ieee.org/ielx7/7083369/10360389/10415293.pdf)）；IEEE 作者中心建议摘要“self-contained; without abbreviations, footnotes, references, or mathematical equations”（[IEEE Author Center](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-the-text-of-your-article/structure-your-article/)）。新稿摘要 192 词，只保留 3 个关键数字。
- **E3 引言**：第一段第二句就进入具体数字，没有一句“为什么值得关心”；贡献列表（p2）是四个模块名加数字，第 4 条“Comprehensive SOTA, Calibration, & Factorial Validation”是“我们做了实验”，不是贡献。新稿改为：发现 / 方法 / 受控评测三条。
- **E4 相关工作**（p2）：三段共约 200 词，偏短；缺少 DREDS 等“深度修复 + 抓取”的工作；“all of these detectors inspect only the inner grasp cylinder”不准确（见 B4）。新稿补了 DREDS、VGN、深度噪声建模，并给出明确的定位句（“We are complementary…”）。
- **E5 参考文献错误**（p6，已核实）：
    - [11] DiPGrasp 作者列表错误。正确为 W. Xu, J. Zhang, T. Tang, Z. Yu, Y. Li, C. Lu，*IEEE RA-L* 9(10): 8314–8321, 2024（[DOI 10.1109/LRA.2024.3443593](https://doi.org/10.1109/LRA.2024.3443593)）。
    - [12] 标题写成了另一篇 ICRA 2024 论文的标题（“Neural Implicit Swept Volume Models for Fast Collision Detection”，Joho 等）。D. Son 等 CoRL 2025 的论文实际标题是 *NeuralSVCD for Efficient Swept Volume Collision Detection*（[arXiv:2509.00499](https://arxiv.org/abs/2509.00499)）。
    - [17] RGBGrasp 卷期页码错误。正确为 *IEEE RA-L* 9(6): 6012–6019, 2024（[DOI 10.1109/LRA.2024.3396101](https://doi.org/10.1109/LRA.2024.3396101)）。
    - p2 “Depth-Anything-V2-Small [18], [19]”：[19] 是 DINOv2，引用它是因为 DA-V2 用了 DINOv2 编码器，但应分开写明。
    - 其余 [1]–[10]、[13]–[16]、[18]–[20] 已通过 Crossref/arXiv/PMLR 核对，信息基本正确（[1][2][14] 页码是 CVF 开放获取版本的页码，与 IEEE Xplore 版本相差几页，属正常）。

### F. 方法清晰度

- **F1 命名模块过多。** BLocal-GPU、RW-CylinderGroup、Soft-DF-Risk、5-token interactive head、16-D polar+axial clearance token、5-point contact-space RGB-prior refinement head、FiLM gate pruning（p2–p3）大多只出现一次、没有定义。规则是：**每个起了名字的模块，都要么有消融证明它有用，要么删掉名字放进实现细节。**
- **F2 魔法数字。** σ_r = 25 mm、σ_n = 9 px、σ_w = 27 px、p_raw = 0.95、p_lift ∈ [0.65, 0.90]、σ_raw ∈ [3, 15] mm…（p2–p3），都没有说明如何选出。
- **F3 “mathematically rigorous”“exact”“guaranteeing”。** 原文（p3）：“The central algorithmic contribution… is a **mathematically rigorous**, density-invariant probabilistic collision operator”。noisy-OR 隐含了“体素相互独立”的假设，原文没有说明。新稿写明了该假设，并放进局限。
- **F4 公式排版损坏。** p3：式 (2) 与式 (5) 在两栏之间**重叠**；式 (3)(4) 溢出到右栏；式 (8) 被截断（“s ∈ {0”）。新稿用多行对齐解决了这些问题（编译无 Overfull 警告）。

### G. 图表与排版

- **G1 截断的纵轴。** 图 1（p4）纵轴从 45 开始（Kinect 图从 32.5 开始），视觉上把 0.76–1.26 pp 的差距放大成好几倍；图中还标着“#1 AP”。新稿改用表格，柱状图只用在比例数据上（纵轴从 0 开始）。
- **G2 图 2、图 3**（p5）：字号太小（打印后无法阅读），两张图都有“(a)(b)”，标签重复；图中嵌着大段文字框。
- **G3 表 III 跨栏溢出**（p6），侵入右栏的参考文献区。
- **G4 标题即结论。** 表 I 标题“BEATS ALL PUBLISHED SOTA…”，图 3 标题“Independent causal ablation **proves**…”。表格标题应描述设置，结论写在正文。
- **G5 内部痕迹。** “B. **P0** Mathematical Invariance & GPU Speed Verification”（p4）中的“P0”像是你自己待办清单里的优先级标签；正文中出现等宽字体的代码名（`Raw-MFCD`、`angle_mod`、`0000--0089`，其中 “--” 直接显示成两个连字符）；大量加粗。
- **G6 夸张用语。** slashes、massive、record、exact、prove、guaranteeing（p1–p5）。学术写作用平实的动词：reduces、improves、we find。

## 4. 值得保留的优点

- **受控对照的思路是对的**：Fair Multi-Sensor（同数据）、parameter-matched DINOv2-RGB（同参数量）、fair-control DF-MFCD（同过滤器）。新稿把它们提升为**主比较**。
- **按场景分组的 Wilcoxon 检验**，避免把同一场景的相关帧当作独立样本，这在机器人论文里并不常见，应保留并写明理由。
- **碰撞解剖**：一个可复用的分析工具，也是全文的灵魂。
- **单元测试**验证密度/距离不变性和不确定性膨胀，干净、有说服力。
- **已有局限一节**，态度诚实，只是需要补上最大的失败案例。

## 5. 下一步

- 新的故事线、投稿期刊选择和完整大纲：见 [新故事线与大纲](outline.md)
- 改前/改后逐段对照：见 [改前/改后对照](comparison.md)
- 必须补的实验与优先级：见 [补实验清单](experiments-todo.md)
- 重写后的 LaTeX 全文：见 [论文源码与 PDF](index.md#files)
