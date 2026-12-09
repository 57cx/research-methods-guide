# 改前 / 改后对照

> 每一组先给出初稿原文（**改前**，标注页码），再给出重写稿（**改后**），最后用中文说明改了什么、为什么这样改。所有数字都来自初稿，没有新增任何实验结果。

## 1. 标题

=== "改前（p1）"

    DiffRisk-Grasp: Uncertainty-Aware Probabilistic Gripper-Shell Risk Fields for 6-DoF Grasping Across Opaque, Cross-Sensor, and Transparent Scenes

=== "改后"

    Beyond the Closing Region: Uncertainty-Aware Gripper-Shell Collision Risk for 6-DoF Grasping under Degraded Depth

**改了什么：**

- 22 词 → 16 词。去掉了 “Probabilistic” 和 “Fields” 这类堆叠的修饰语（“uncertainty-aware” 已经隐含了概率）。
- “Across Opaque, Cross-Sensor, and Transparent Scenes” 是三个场景的清单；合并为一个概念 “under Degraded Depth”。
- 新增 “Beyond the Closing Region”：把**洞见**放进标题。读者看到标题就知道你的论点是“检测器只看闭合区，问题在外面”。

## 2. 摘要

=== "改前（p1，约 379 词，约 58 个数字）"

    State-of-the-art 6-DoF grasp detectors such as EconomicGrasp achieve strong accuracy on clean structured-light RGB-D benchmarks, yet suffer severe performance drops across heterogeneous depth sensors (Azure Kinect ToF noise, StereoBM holes) and real transparent objects. Existing differentiable collision planners assume clean deterministic 3D geometry, whereas RGB-D grasp detectors treat collision avoidance as a decoupled post-hoc binary filter blind to geometric uncertainty. Through exact part-level conditional collision anatomy across 40,000 proposals on unseen real transparent scenes (TRANSCG), we prove that 94.43% of all collisions (96.60% on transparent objects) involve the outer gripper fingers because standard grasp heads inspect only the inner closing cylinder. We introduce DiffRisk-Grasp, a unified risk-driven 6-DoF grasping framework trained exclusively on 100% real opaque GraspNet-1Billion data (0000--0089) with zero synthetic depth corruption and zero transparent labels. DiffRisk-Grasp couples four components into a single probabilistic pipeline: (1) a GPU-native Multi-Scale Boundary-Anchored Dual Field (6.6 ms) that computes an observable consistency signal r_cons (AUROC≤50mm = 0.813) and lifts transparent holes (74.86% → 96.06% coverage, −71.2% gross outlier MAE); (2) Reliability-Weighted Local Cylinder Aggregation (RW-CylinderGroup); (3) a Probabilistic Voxel-Normalized Gaussian Gripper-Shell Risk Field (4.6 ms, 8.6× faster than point-summing) that decouples voxel existence p_exist(v) from spatial uncertainty σ_v—guaranteeing exact sampling-density and camera-range invariance (0.0000 spread) and conservative Gaussian dilation of uncertain obstacles—to compute exact closed-form noisy-OR collision probabilities P_col ∈ [0, 1] across 12 in-plane rotations directly inside the decoder, driving angle selection and score calibration via explicit expected-collision supervision L_risk; and (4) an Additive Dual-Field Risk Safety Gate (Soft-DF-Risk). On Official 9-Scene GraspNet-1Billion (100--180), DiffRisk-Grasp outperforms official EconomicGrasp by +1.26 pp on RealSense (49.76% vs. 48.50%, 20.93% Coll; 49.26% under identical Raw-MFCD) and by +9.81 pp on Azure Kinect (44.87% vs. 35.06%, +4.11 pp over Fair Multi-Sensor EconomicGrasp, +1.64 pp over parameter-matched DINOv2-RGB), while running end-to-end at 9.00 FPS (111.15 ms). Zero-shot on 400 unseen real TRANSCG frames (10 independent scenes), DiffRisk-Grasp slashes D435 transparent collision to 29.78% (−26.00 pp vs. EconomicGrasp+Raw-MFCD, −20.80 pp vs. fair-control EconomicGrasp+DF-MFCD, scene-grouped Wilcoxon p = 0.00586 on TransColl, p = 0.00195 on Coll and CF-Trans) and reaches 40.67% valid transparent grasps; even with zero post-filtering (NoCD), DiffRisk-Grasp cuts transparent collision by −22.59 pp (55.91% → 33.32%) and outperforms filtered EconomicGrasp+DF-MFCD by +9.25 pp (p = 0.00586).

=== "改后（192 词，3 个关键数字）"

    Single-view 6-DoF grasp detectors trained on clean structured-light depth degrade sharply when depth is corrupted, as happens with transparent objects or time-of-flight sensors. We ask where these failures come from. Analyzing 40,000 grasp proposals of a state-of-the-art detector on unseen real transparent scenes, we find that 94% of colliding grasps involve the outer gripper fingers—a region the grasp head never inspects and that a post-hoc collision filter can only check against the very depth that is missing. Motivated by this finding, we propose DiffRisk-Grasp, which estimates the collision probability of the whole gripper body inside the grasp decoder. A depth–prior consistency signal turns unreliable depth into per-voxel spatial uncertainty, and a voxel-normalized Gaussian shell field converts it into closed-form collision probabilities for every in-plane rotation, so that uncertain obstacles grow rather than vanish. These probabilities refine rotation selection and grasp scores, and are supervised by an expected-collision loss that requires no extra labels. Trained only on opaque GraspNet-1Billion scenes, DiffRisk-Grasp lowers collisions on transparent objects in unseen real TransCG scenes from 51% to 31% under the same collision filter as the baseline, and improves cross-sensor average precision without degrading the clean sensor. 【待补实验：E1 真机结果一句话】

**改了什么：**

| 维度 | 改前 | 改后 |
|---|---|---|
| 结构 | 背景 → 缺口 → 发现 → 四个组件逐一列举 → 两组数字 | 问题 → **问句** → 发现 → 方法（一个想法）→ 一个主结果 → 一个次结果 →（真机） |
| 数字 | 约 58 个，含毫秒数、p 值、AUROC | 3 个：94%、51% → 31%（同过滤器） |
| 符号/代码名 | r_cons、P_col、L_risk、Raw-MFCD、NoCD、0000--0089 | 无（IEEE 要求摘要中不含公式和未定义缩写） |
| 主结果 | “−26.00 pp vs. EconomicGrasp+Raw-MFCD”（混入过滤器差异） | “51% → 31% **under the same collision filter**”（只换网络） |
| 措辞 | prove、exact、guaranteeing、slashes | find、propose、lowers |

**一个检验摘要的办法：** 合上论文，让同学只读摘要，然后问他三个问题：你在解决什么问题？核心想法是什么？证据有多强？改前的版本，答案多半是“好像做了很多模块”；改后的版本，答案应该是“检测器撞的是外指，作者让检测器在不确定性下算外壳的碰撞概率，透明碰撞从 51% 降到 31%”。

## 3. 贡献列表

=== "改前（p2）"

    - Probabilistic Voxel-Normalized Gaussian Gripper-Shell Risk Field: A fast (4.62 ms, 8.64× faster than global point scanning) differentiable operator over 12 in-plane rotations and 5 gripper-shell volumes that guarantees exact sampling-density and camera-range invariance (0.00000 spread) and conservative Gaussian dilation of uncertain raw and lifted voxels.
    - Risk-Driven Pose Generation & Explicit L_risk Supervision: Direct risk-driven refinement of 12-angle logits and bidirectional post-rotation score calibration trained end-to-end with explicit differentiable expected-collision supervision L_risk using zero additional labels (+745 head parameters, 9.00 FPS end-to-end).
    - GPU-Native Dual-Field Geometry & Observable Consistency Sensing: A 6.56 ms GPU-native multiscale boundary-anchored dual field (BLocal-GPU) with observable consistency r_cons (AUROC≤50mm = 0.8133) that lifts transparent coverage from 74.86% to 96.06% and slashes gross MAE by −71.2%, paired with RW-CylinderGroup and an empirically validated additive dual-field safety gate (Soft-DF-Risk).
    - Comprehensive SOTA, Calibration, & Factorial Validation: Across Official 9-Scene GraspNet-1Billion (RealSense & Kinect), 400 unseen real TRANSCG frames (200 D435 + 200 L515), 25-Scene Isaac Sim 5.1 physical StereoBM clearing, 10-bin probabilistic calibration (ECE/Brier/AUROC), 4/8/12/16-angle Pareto sweeps, and independent 2×2 factorial ablations, DiffRisk-Grasp consistently outperforms published SOTA and fair baselines—even outperforming filtered baselines with zero post-filtering (NoCD).

=== "改后"

    - A diagnosis of where a state-of-the-art detector fails under degraded depth: collisions on real transparent scenes are dominated by the outer fingers, which current grasp heads do not inspect (Sec. III).
    - An uncertainty-aware gripper-shell risk field that is density- and range-invariant by construction, dilates uncertain obstacles, runs in 4.62 ms, and drives rotation selection and score calibration through a label-free expected-collision loss with 745 additional parameters (Sec. IV).
    - A controlled evaluation that separates the effect of the network from that of the collision filter and of multi-sensor training data: zero-shot real transparent scenes, cross-sensor GraspNet-1Billion with data- and parameter-matched baselines, operator-level tests, ablations, 【待补实验：E1 真机闭环抓取】, and released code.

**改了什么：**

- **四条 → 三条，而且三条是三种不同类型的贡献**：一个发现（新知识）、一个方法（新工具）、一套评测（新证据）。改前的前三条都是“方法模块”，第四条是“我们做了很多实验”，后者算不上贡献。
- **把“发现”列为第一条贡献。** 很多学生觉得“分析”不算贡献，其实一个可靠的、别人没注意到的观察，往往是审稿人记得最牢的部分。
- **每条后面都指向章节**（Sec. III / IV），审稿人可以直接去核对。
- 原来第 1、2 条合并成一条（风险场和由它驱动的解码本来就是一件事），原来第 3 条降级为“支撑部件”，在方法 A 小节介绍。
- 第三条强调“separates the effect of…”：这是对审稿人最有力的一句话，因为它预先回答了“提升是不是来自数据或过滤器”。

## 4. 引言开头

=== "改前（p1）"

    Reliable 6-DoF grasp detection from single-view RGB-D observations is foundational for unstructured robotic manipulation [1], [2], [4], [6]. Although modern sparse-voxel detectors such as EconomicGrasp [6] achieve high accuracy on clean structured-light benchmarks (RealSense D435 on opaque objects), deploying the same weights across heterogeneous depth sensors (Azure Kinect ToF flying pixels, StereoBM textureless holes) or real transparent glassware induces severe degradation: AP on Azure Kinect collapses from 48.50% to 35.06%, and collision rates on unseen real transparent scenes (TRANSCG [8]) exceed 55%.

    Existing remedies fail to resolve two coupled physical bottlenecks:
    1) Sensor-Shift Geometry Degradation: …
    2) Decoupled Collision Avoidance & Outer-Finger Blindness: …

=== "改后"

    Single-view 6-DoF grasp detectors have become the default perception module for picking in clutter [1]–[6]. They are trained and benchmarked largely on clean structured-light depth, but the depth a robot actually sees is often worse: transparent objects return holes or pass-through points [7], [8], and time-of-flight sensors add flying pixels and range-dependent noise [9]. The cost is large. In our evaluation, the official EconomicGrasp [6] model drops from 48.50% to 35.06% AP when the same weights are run on Azure Kinect instead of RealSense, and on unseen real transparent scenes from TransCG [8] more than half of its grasps on transparent objects collide (55.78%).

    Where do these failures come from? We answer this question directly by attributing every collision of 40,000 unfiltered proposals on real transparent scenes to the gripper part that causes it (Sec. III). The answer is strikingly concentrated: 94.43% of colliding grasps involve the outer fingers (96.60% on transparent objects), whereas the palm and the approach corridor are involved in only 6.45% and 10.70%. This points to a structural blind spot. …

**改了什么：**

- **第一段的逻辑链变清楚了**：检测器是主流 → 但训练用的是干净深度 → 真实深度更差（每种情形各给一个引用）→ 代价有多大（两个数字）。改前第一句是常见的空话（“…is foundational for…”），第二句塞进了四个括号。
- **用问句开启第二段**：“Where do these failures come from?” 这是整篇论文的“钩子”，后面的方法都在回答它。
- **“two coupled physical bottlenecks”被拆掉了。** 两个瓶颈对应两套方案，会让读者以为这篇论文在解决两个问题。改后只有一个问题（失败来自外指），传感器偏移变成“不确定性从哪里来”这个子问题。
- **“collapses”“exceed 55%”换成了平实的写法和精确的数字**（55.78%，并说明是“透明物体上的抓取”）。
- 注意：“48.50% → 35.06%”在改后仍然保留，但只用来**说明问题有多严重**，不再用作方法的提升幅度（见下一节）。

## 5. 一个实验小节：跨传感器（GraspNet-1Billion）

=== "改前（p4, IV-C）"

    Table I and Fig. 1 report official GraspNetEval results across 9 stratified test scenes (100,110,...,180; 2,304 frames per camera). Under identical Raw-MFCD filtering, DiffRisk-Grasp outperforms official EconomicGrasp by +0.76 pp on RealSense (49.26% vs. 48.50%) and +9.82 pp on Azure Kinect (44.88% vs. 35.06%), while beating Fair MS EconomicGrasp by +1.66 pp (RS) / +4.12 pp (Kinect) and parameter-matched DINOv2-RGB by +1.72 pp (RS) / +1.65 pp (Kinect). Notably, even with zero post-filtering (NoCD), DiffRisk-Grasp achieves 47.64% (RS) and 43.53% (Kinect)—outperforming filtered Fair MS and DINOv2-RGB on both sensors. Pairing with Soft-DF-Risk reaches 49.76% AP (20.93% Coll, record 64.14% Similar) on RealSense and 44.87% AP (29.11% Coll) on Kinect.

    Why Kinect Gains +9.81 pp vs. RealSense +1.26 pp. Depth-quality stratification across the 9 test scenes (144 frames/camera) reveals that RealSense provides 94.04% valid depth coverage … Consequently, our uncertainty-aware encoding and risk field yield the largest improvements under severe sensor degradation (Seen +7.84, Similar +16.48, Novel +5.96 pp on Kinect) while still improving clean RealSense across every split.

=== "改后（Sec. V-C, Q2）"

    Table II separates three effects that a single comparison against the official model would conflate. Training data: simply adding Kinect scenes lifts EconomicGrasp on Kinect from 35.06% to 40.76% AP but costs 0.90 pp on RealSense (48.50%→47.60%), a mild negative transfer. Extra image features: the parameter-matched DINOv2-RGB model reaches 43.23% on Kinect but does not recover RealSense (47.54%). Our components: under the same raw MFCD, DiffRisk-Grasp improves over the strongest controlled baseline by 1.65 pp on Kinect (44.88% vs. 43.23%) and by 1.72 pp on RealSense (49.26% vs. 47.54%), and is the only multi-sensor model that exceeds the RealSense-only official model on RealSense (+0.76 pp). Without any filter, DiffRisk-Grasp matches the filtered controlled baselines in AP but has a higher collision rate, so the filter remains useful on opaque scenes. Kinect frames have lower valid-depth coverage than RealSense (87.33% vs. 94.04%) and 35.7% fewer workspace points per frame, which is where reliability-aware encoding is expected to matter most. 【待核实：Seen/Similar/Novel 的提升算不出来】【待补实验：E4 种子方差】

**改了什么：**

1. **从“我们赢了多少”改成“提升从哪里来”。** 同样一张表，改前是一串“+x pp”，改后把它拆成三种效应：训练数据（+5.70）、额外图像特征（再 +2.47，前提是 DINOv2-RGB 也用同样的 RS+K 数据训练，初稿没写明，需核实）、本文组件（再 +1.65）。审稿人最想知道的就是最后这个数，而你的表里本来就有它。
2. **主动承认负面结果。** “Without any filter… has a higher collision rate”（27.20% vs 23.6% 左右）。改前写的是“NoCD outperforms filtered baselines”，只说 AP 不说碰撞率。
3. **删掉了“record 64.14% Similar”。** 在只有 3 个场景的划分上谈“纪录”没有意义。
4. **“Why Kinect gains +9.81 pp”这一段不再成立**（+9.81 主要来自训练数据），所以改成一句关于深度质量的、谨慎的解释（“is expected to matter most”），而不是因果断言（“Consequently…”）。
5. **算不出来的数字不写。** Seen/Similar/Novel 的 +7.84/+16.48/+5.96 无法从表 I 复现，改后标成【待核实】，核对之前不进入正文。
6. 同一比较只用一对行（Raw-MFCD 对 Raw-MFCD），不再在 44.87 和 44.88 之间来回切换。

## 6. 小结：从这份对照里学到的写作规则

1. **一篇论文只讲一个故事**；其余内容要么为这个故事服务，要么删掉。
2. **先讲发现，再讲方法**；方法是对发现的回应。
3. **每个数字只证明一件事**；比较时一次只改变一个因素（数据、网络、过滤器）。
4. **数字越少，越有分量**：摘要里 3 个数字远胜 58 个。
5. **主动写出弱点**（无过滤时碰撞更高、L515 失败），审稿人会因此更相信你的强项。
6. **措辞跟证据走**：相关 → “we find”；受控实验 → “X reduces Y”；只有数学推导才用 “prove”。
