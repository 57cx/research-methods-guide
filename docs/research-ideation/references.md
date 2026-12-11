# 参考文献（已核实）

> 本部分（选题调研实战）引用的全部来源。**核实方式**：arXiv 条目用 arXiv API 按 ID 回查标题和作者；DOI 条目用 Crossref API 回查标题、第一作者、刊物和年份；硬件参数来自官方或经销商页面（2026-12-11 访问，UTC+9）。回查不一致的条目已按标题重新检索纠正。未能核实的事项不在此表，见[创新矩阵页的待核实清单](innovation-matrix.md#to-verify)。

## 硬件参数

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 1 | [AgileX PiPER 产品页](https://global.agilex.ai/products/piper) | 官方网页 | 负载、臂展、重复定位精度 |
| 2 | [RealSense D405 产品页](https://www.realsenseai.com/products/stereo-depth-camera-d405/) | 官方网页 | 理想范围与最小测距 |
| 3 | [RealSense D435i 产品页](https://realsenseai.com/products/depth-camera-d435i/) | 官方网页 | 理想范围与最小测距 |
| 4 | [RealSense 深度相机调参白皮书](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/) | 官方网页 | 深度误差随距离平方增长 |
| 5 | [Unitree GO2 规格表（经销商转载官方数据）](https://www.docs.quadruped.de/projects/go2/html/Overview_1.html) | 官方网页（非原厂，官方原始页待核实） | 重量、负载、尺寸 |

## 抓取位姿检测

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 6 | [Mahler et al. Dex-Net 2.0. 2017](https://arxiv.org/abs/1703.09312) | arXiv API | 解析质量 + 合成数据训练 |
| 7 | [Morrison et al. Closing the Loop for Robotic Grasping (GG-CNN). 2018](https://arxiv.org/abs/1804.05172) | arXiv API | 闭环实时抓取 |
| 8 | [Mousavian et al. 6-DOF GraspNet. 2019](https://arxiv.org/abs/1905.10520) | arXiv API | 变分 6-DoF 抓取生成 |
| 9 | [Sundermeyer et al. Contact-GraspNet. 2021](https://arxiv.org/abs/2103.14127) | arXiv API | 杂乱场景接触点式抓取 |
| 10 | [Breyer et al. Volumetric Grasping Network. 2021](https://arxiv.org/abs/2101.01132) | arXiv API | TSDF 体素抓取 |
| 11 | [Fang et al. GraspNet-1Billion. CVPR 2020](https://doi.org/10.1109/CVPR42600.2020.01146) | Crossref | 大规模抓取基准 |
| 12 | [Fang et al. AnyGrasp. 2022](https://arxiv.org/abs/2212.08333) | arXiv API | 时空鲁棒抓取感知 |
| 13 | [Jayakumar et al. Zero-Shot Grasping from Local Surface Geometry (RCVGrasp). 2026](https://arxiv.org/abs/2611.39951) | arXiv API | 局部面片对的零样本抓取 |
| 14 | [Zhou et al. LOD-Grasp. 2026](https://arxiv.org/abs/2612.13117) | arXiv API | 语言对齐扩散的任务抓取 |

## 难感知物体深度

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 15 | [Sajjan et al. ClearGrasp. 2019](https://arxiv.org/abs/1910.02550) | arXiv API | 透明物体深度补全 |
| 16 | [Ichnowski et al. Dex-NeRF. 2021](https://arxiv.org/abs/2110.14217) | arXiv API | NeRF 抓透明物体 |
| 17 | [Dai et al. GraspNeRF. 2022](https://arxiv.org/abs/2210.06575) | arXiv API | 多视角可泛化 NeRF 抓取 |
| 18 | [Fang et al. TransCG. 2022](https://arxiv.org/abs/2202.08471) | arXiv API | 透明物体深度数据集 |
| 19 | [Dai et al. DREDS. 2022](https://arxiv.org/abs/2208.03792) | arXiv API | 反光透明物体深度仿真与恢复 |
| 20 | [Yang et al. Depth Anything. 2024](https://arxiv.org/abs/2401.10891) | arXiv API | 单目深度基础模型 |
| 21 | [Yang et al. Depth Anything V2. 2024](https://arxiv.org/abs/2406.09414) | arXiv API | 单目深度基础模型 |
| 22 | [Wen et al. FoundationStereo. 2025](https://arxiv.org/abs/2501.09898) | arXiv API | 零样本立体匹配 |
| 23 | [Rasool et al. Why Does Sensor Depth Fail Learned Manipulation Policies? 2026](https://arxiv.org/abs/2611.33352) | arXiv API | 空洞比噪声更致命 |

## 闭环与主动感知

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 24 | [Bajcsy. Active perception. Proc. IEEE 1988](https://doi.org/10.1109/5.5968) | Crossref | 主动感知 |
| 25 | [Bajcsy et al. Revisiting Active Perception. 2016](https://arxiv.org/abs/1603.02729) | arXiv API | 主动感知综述 |
| 26 | [Chaumette & Hutchinson. Visual servo control I. IEEE RAM 2006](https://doi.org/10.1109/MRA.2006.250573) | Crossref | 视觉伺服教程 |
| 27 | [Breyer et al. Closed-Loop Next-Best-View Planning for Target-Driven Grasping. 2022](https://arxiv.org/abs/2207.10543) | arXiv API | 抓取导向 NBV |
| 28 | [Ren et al. EnRoute3D. 2026](https://arxiv.org/abs/2612.13083) | arXiv API | 移动机械臂主动探索盲区 |

## 视觉运动策略与 VLA

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 29 | [Zhao et al. ACT / ALOHA. 2023](https://arxiv.org/abs/2304.13705) | arXiv API | 低成本精细模仿学习 |
| 30 | [Chi et al. Diffusion Policy. 2023](https://arxiv.org/abs/2303.04137) | arXiv API | 扩散策略 |
| 31 | [Ze et al. 3D Diffusion Policy. 2024](https://arxiv.org/abs/2403.03954) | arXiv API | 点云扩散策略 |
| 32 | [Chi et al. Universal Manipulation Interface. 2024](https://arxiv.org/abs/2402.10329) | arXiv API | 手持示教采集 |
| 33 | [Brohan et al. RT-2. 2023](https://arxiv.org/abs/2307.15818) | arXiv API | VLA |
| 34 | [Kim et al. OpenVLA. 2024](https://arxiv.org/abs/2406.09246) | arXiv API | 开源 VLA |
| 35 | [Octo Model Team. Octo. 2024](https://arxiv.org/abs/2405.12213) | arXiv API | 通用策略 |
| 36 | [Black et al. π0. 2024](https://arxiv.org/abs/2410.24164) | arXiv API | flow 型 VLA |
| 37 | [Lee et al. CoRGI. 2026](https://arxiv.org/abs/2612.06850) | arXiv API | 推理时碰撞引导 |
| 38 | [Wen et al. FoundationPose. 2023](https://arxiv.org/abs/2312.08344) | arXiv API | 新物体 6D 位姿跟踪 |

## 触觉与接触

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 39 | [Yuan et al. GelSight. Sensors 2017](https://doi.org/10.3390/s17122762) | Crossref | 视触觉 |
| 40 | [Lambeta et al. DIGIT. 2020](https://arxiv.org/abs/2005.14679) | arXiv API | 低成本视触觉 |
| 41 | [Calandra et al. More Than a Feeling. 2018](https://arxiv.org/abs/1805.11085) | arXiv API | 视触觉抓取与重抓 |
| 42 | [Bhirangi et al. AnySkin. 2024](https://arxiv.org/abs/2409.08276) | arXiv API | 即插即用磁性皮肤 |
| 43 | [Tsukakoshi et al. Act with Sight, Verify by Touch. 2026](https://arxiv.org/abs/2612.05625) | arXiv API | 触觉记忆重排 VLA 动作 |

## 不确定性量化

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 44 | [Kendall & Gal. What Uncertainties Do We Need... 2017](https://arxiv.org/abs/1703.04977) | arXiv API | 两类不确定性 |
| 45 | [Gal & Ghahramani. Dropout as a Bayesian Approximation. 2015](https://arxiv.org/abs/1506.02142) | arXiv API | MC Dropout |
| 46 | [Lakshminarayanan et al. Deep Ensembles. 2016](https://arxiv.org/abs/1612.01474) | arXiv API | 深度集成 |
| 47 | [Angelopoulos & Bates. A Gentle Introduction to Conformal Prediction. 2021](https://arxiv.org/abs/2107.07511) | arXiv API | 共形预测 |
| 48 | [Sarowar et al. Pose accuracy is not grasp reliability. 2026](https://arxiv.org/abs/2609.13235) | arXiv API | 位姿合格≠能抓住 |

## 机械智能与柔顺

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 49 | [Lozano-Pérez, Mason & Taylor. Fine-motion strategies. IJRR 1984](https://doi.org/10.1177/027836498400300101) | Crossref | 用接触消除不确定性 |
| 50 | [Burridge, Rizzi & Koditschek. Sequential Composition. IJRR 1999](https://doi.org/10.1177/02783649922066385) | Crossref | 漏斗 |
| 51 | [Whitney. Quasi-Static Assembly of Compliantly Supported Rigid Parts. 1982](https://doi.org/10.1115/1.3149634) | Crossref | 被动柔顺装配 |
| 52 | [Hogan. Impedance Control Part I. 1985](https://doi.org/10.1115/1.3140702) | Crossref | 阻抗控制 |
| 53 | [Brown et al. Jamming gripper. PNAS 2010](https://doi.org/10.1073/pnas.1003250107) | Crossref | 阻塞夹爪 |
| 54 | [Odhner et al. A compliant, underactuated hand. IJRR 2014](https://doi.org/10.1177/0278364913514466) | Crossref | 柔顺欠驱动手 |
| 55 | [Becker et al. Active entanglement. 2022](https://arxiv.org/abs/2202.00761) | arXiv API | 缠绕式随机抓取 |
| 56 | [Sharon, Hogan & Hardt. The macro/micro manipulator. 1993](https://doi.org/10.1016/0736-5845%2893%2990056-p) | Crossref | 宏-微结构 |
| 57 | [Todorov et al. MuJoCo. IROS 2012](https://doi.org/10.1109/IROS.2012.6386109) | Crossref | 物理引擎 |

## 腿臂全身控制（学习式）

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 58 | [Fu, Cheng & Pathak. Deep Whole-Body Control. 2022](https://arxiv.org/abs/2210.10044) | arXiv API | 统一腿臂策略 |
| 59 | [Cheng et al. Legs as Manipulator. 2023](https://arxiv.org/abs/2303.11330) | arXiv API | 腿做操作 |
| 60 | [Liu et al. Visual Whole-Body Control. 2024](https://arxiv.org/abs/2403.16967) | arXiv API | 视觉全身抓取 |
| 61 | [Pan et al. RoboDuet. 2024](https://arxiv.org/abs/2403.17367) | arXiv API | 腿臂协同策略 |
| 62 | [Ha et al. UMI on Legs. 2024](https://arxiv.org/abs/2407.10353) | arXiv API | 操作中心的全身控制 |
| 63 | [Portela et al. Learning Force Control for Legged Manipulation. 2024](https://arxiv.org/abs/2405.01402) | arXiv API | 腿臂力控 |
| 64 | [Zhang et al. Learning Multi-Stage Pick-and-Place with a Legged Mobile Manipulator (SLIM). 2025](https://arxiv.org/abs/2509.03859) | arXiv API | 仿真训练多阶段抓放 |
| 65 | [Hu et al. TAC-LOCO. 2026](https://arxiv.org/abs/2607.10132) | arXiv API | 触觉加入全身 RL |
| 66 | [Xu et al. QuadArm-VLA. 2026](https://arxiv.org/abs/2611.40244) | arXiv API | 腿臂 VLA 接口 |

## 腿臂全身控制（模型式）

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 67 | [Bellicoso et al. ALMA. ICRA 2019](https://doi.org/10.1109/ICRA.2019.8794273) | Crossref | 力矩可控腿臂 |
| 68 | [Sleiman et al. A Unified MPC Framework. 2021](https://arxiv.org/abs/2103.00946) | arXiv API | 统一全身 MPC |
| 69 | [Ma et al. Combining Learning-based Locomotion Policy with Model-based Manipulation. 2022](https://arxiv.org/abs/2201.03871) | arXiv API | 学习 + 模型混合 |
| 70 | [Molnar et al. Whole-Body Inverse Dynamics MPC. 2025](https://arxiv.org/abs/2511.19709) | arXiv API | B2 + Z1 上的全身 MPC |

## 四足视觉伺服与系统

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 71 | [Parosi et al. Kinematically-Decoupled Impedance Control... Quadruped Manipulators. 2023](https://arxiv.org/abs/2307.04918) | arXiv API | HyQReal 上的 IBVS 抓取 |
| 72 | [Wu et al. Helpful DoggyBot. 2024](https://arxiv.org/abs/2410.00231) | arXiv API | 四足 + VLM 取物 |
| 73 | [Lin et al. LocoMan. 2024](https://arxiv.org/abs/2403.18197) | arXiv API | 腿上轻量操作器 |
| 74 | [Arm et al. Pedipulate. 2024](https://arxiv.org/abs/2402.10837) | arXiv API | 用腿操作 |
| 75 | [Qiu et al. WildLMa. 2024](https://arxiv.org/abs/2411.15131) | arXiv API | 野外长时程腿臂操作 |
| 76 | [Qiu et al. GeFF. 2024](https://arxiv.org/abs/2403.07563) | arXiv API | 特征场移动操作 |
| 77 | [Langella et al. LocoPilot. 2026](https://arxiv.org/abs/2610.27998) | arXiv API | Go2 + Piper L 遥操作与数据 |

## 移动中操作与动态抓取

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 78 | [Burgess-Limerick et al. Reactive Mobile Manipulation On-The-Move. 2022](https://arxiv.org/abs/2212.06991) | arXiv API | 边走边抓 |
| 79 | [Akinola et al. Dynamic Grasping with Reachability and Motion Awareness. 2021](https://arxiv.org/abs/2103.10562) | arXiv API | 抓运动物体 |
| 80 | [Zhang et al. Catch It!. 2024](https://arxiv.org/abs/2409.10319) | arXiv API | 移动灵巧手接物 |
| 81 | [D'Ambrosio et al. Robot Table Tennis. 2024](https://arxiv.org/abs/2408.03906) | arXiv API | 高速感知与预测 |

## 站位与可达

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 82 | [Zacharias et al. Capturing robot workspace structure. IROS 2007](https://doi.org/10.1109/IROS.2007.4399105) | Crossref | 可达图 |
| 83 | [Vahrenkamp et al. Robot placement based on reachability inversion. ICRA 2013](https://doi.org/10.1109/icra.2013.6630839) | Crossref | 逆可达底座放置 |
| 84 | [Yoshikawa. Manipulability of Robotic Mechanisms. IJRR 1985](https://doi.org/10.1177/027836498500400201) | Crossref | 可操作度 |

## 跨领域：医学

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 85 | [Nakamura et al. Heartbeat synchronization for robotic cardiac surgery. ICRA 2001](https://doi.org/10.1109/robot.2001.932903) | Crossref | 心跳同步 |
| 86 | [Ginhoux et al. Active filtering of physiological motion... predictive control. T-RO 2005](https://doi.org/10.1109/tro.2004.833812) | Crossref | 生理运动预测补偿 |
| 87 | [Yuen et al. 3D Ultrasound-Guided Motion Compensation... 2008](https://doi.org/10.1007/978-3-540-85988-8_85) | Crossref | 超声引导运动补偿 |
| 88 | [Riviere et al. Toward active tremor canceling... 2003](https://doi.org/10.1109/tra.2003.817506) | Crossref | 震颤消除 |
| 89 | [van Herk et al. The probability of correct target dosage. IJROBP 2000](https://doi.org/10.1016/S0360-3016%2800%2900518-6) | Crossref | 放疗边距 |

## 跨领域：空间与空中

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 90 | [Umetani & Yoshida. Generalized Jacobian. 1989](https://doi.org/10.1109/70.34766) | Crossref | 广义雅可比 |
| 91 | [Dubowsky & Papadopoulos. Free-flying and free-floating space robots. 1993](https://doi.org/10.1109/70.258046) | Crossref | 漂浮基座动力学 |
| 92 | [Nenchev et al. Reaction null-space control. 1999](https://doi.org/10.1109/70.817666) | Crossref | 反作用零空间 |
| 93 | [Ruggiero et al. Aerial Manipulation: A Literature Review. RA-L 2018](https://doi.org/10.1109/LRA.2018.2808541) | Crossref | 空中操作 |
| 94 | [Hilkert. Inertially stabilized platform technology. IEEE CSM 2008](https://doi.org/10.1109/MCS.2007.910256) | Crossref | 惯性稳定平台 |
| 95 | [Chu et al. Ship Motion Prediction into Active Heave Compensation. ICIEA 2020](https://doi.org/10.1109/iciea48937.2020.9248283) | Crossref | 升沉补偿 + 运动预测 |

## 跨领域：控制理论

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 96 | [Francis & Wonham. The internal model principle. Automatica 1976](https://doi.org/10.1016/0005-1098%2876%2990006-6) | Crossref | 内模原理 |
| 97 | [Hara et al. Repetitive control system. IEEE TAC 1988](https://doi.org/10.1109/9.1274) | Crossref | 重复控制 |
| 98 | [Chen et al. Disturbance-Observer-Based Control... Overview. IEEE TIE 2016](https://doi.org/10.1109/TIE.2015.2478397) | Crossref | 扰动观测器 |
| 99 | [Singer & Seering. Preshaping Command Inputs. 1990](https://doi.org/10.1115/1.2894142) | Crossref | 输入整形 |
| 100 | [Kalman. A New Approach to Linear Filtering and Prediction Problems. 1960](https://doi.org/10.1115/1.3662552) | Crossref | Kalman 滤波 |
| 101 | [Arimoto et al. Bettering operation of robots by learning. 1984](https://doi.org/10.1002/rob.4620010203) | Crossref | 迭代学习控制 |

## 跨领域：生物与运动科学

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 102 | [Pozzo et al. Head stabilization during various locomotor tasks in humans. 1990](https://doi.org/10.1007/bf00230842) | Crossref | 人行走头部稳定 |
| 103 | [Pete et al. Passive avian head stabilization in flapping flight. 2015](https://doi.org/10.1098/rsif.2015.0508) | Crossref | 鸟类头部被动稳定 |
| 104 | [Necker. Head-bobbing of walking birds. 2007](https://doi.org/10.1007/s00359-007-0281-3) | Crossref | 鸟类点头 |
| 105 | [Frost. The Optokinetic Basis of Head-Bobbing in the Pigeon. 1978](https://doi.org/10.1242/jeb.74.1.187) | Crossref | 鸽子点头的视觉机制 |
| 106 | [Brighton et al. Peregrine falcons and proportional navigation. PNAS 2017](https://doi.org/10.1073/pnas.1714532114) | Crossref | 比例导引 |
| 107 | [Kane et al. When hawks attack. JEB 2015](https://doi.org/10.1242/jeb.108597) | Crossref | 苍鹰追击 |
| 108 | [Todorov & Jordan. Optimal feedback control. Nat. Neurosci. 2002](https://doi.org/10.1038/nn963) | Crossref | 最小干预原则 |
| 109 | [Scholz & Schöner. The uncontrolled manifold concept. 1999](https://doi.org/10.1007/s002210050738) | Crossref | UCM |
| 110 | [Elliott et al. A century later: Woodworth's two-component model. 2001](https://doi.org/10.1037/0033-2909.127.3.342) | Crossref | 两阶段伸手 |
| 111 | [Fitts. Information capacity of the human motor system. 1954](https://doi.org/10.1037/h0055392) | Crossref | Fitts 定律 |
| 112 | [Smeets & Brenner. A New View on Grasping. 1999](https://doi.org/10.1123/mcj.3.3.237) | Crossref | 逐指瞄准 |

## 跨领域：决策、金融与摄影

| # | 文献 | 核实方式 | 在本部分的用途 |
|---|---|---|---|
| 113 | [Howard. Information Value Theory. 1966](https://doi.org/10.1109/TSSC.1966.300074) | Crossref | 信息价值 |
| 114 | [Wald. Sequential Tests of Statistical Hypotheses. 1945](https://doi.org/10.1214/aoms/1177731118) | Crossref | 序贯检验 |
| 115 | [Rockafellar & Uryasev. Optimization of CVaR. 2000](https://doi.org/10.21314/JOR.2000.038) | Crossref | 尾部风险 |
| 116 | [Hasinoff et al. Burst photography (HDR+). TOG 2016](https://doi.org/10.1145/2980179.2980254) | Crossref | 连拍合成 |
| 117 | [Grundmann et al. Auto-directed video stabilization. CVPR 2011](https://doi.org/10.1109/CVPR.2011.5995525) | Crossref | 视频防抖 |

共 117 条，其中文献 112 条、硬件参数页 5 条。
