---
title: 第 26 章　真机与仿真实战：GO2 + PiPER + RealSense 的实验工作流
date: 2026-12-09
summary: 把前面各章的方法落到“四足 + 机械臂 + 深度相机”的具体硬件上：系统架构，GO2 的 SDK/网络/仿真，PiPER 的 CAN 与 SDK，RealSense 采集，rosbag2/MCAP 记录，手眼标定（附合成数据实验），一次抓取实验的协议，以及真机安全红线。所有硬件事实均来自官方仓库说明，未核实的写“待核实”。
tags: [工具链实战, Unitree GO2, AgileX PiPER, RealSense, ROS2, MuJoCo, 手眼标定, rosbag2, MCAP, 真机安全]
---

# 第 26 章　真机与仿真实战：GO2 + PiPER + RealSense 的实验工作流

!!! abstract "本章你会得到什么"
    - “四足 + 机械臂 + 腕部/机身深度相机”的**系统架构图**与每个接口的通信方式；
    - **GO2**：SDK 安装、网络、高/低层控制、**MuJoCo 仿真**（sim-to-real 验证）；
    - **PiPER**：CAN 模块的查找与激活、SDK 读取关节、固件版本与接口的坑；
    - **RealSense**：D435i / D405 的定位区别、Python 采集脚本；
    - **rosbag2 + MCAP** 的记录方式；
    - **手眼标定**：原理、OpenCV 接口、以及一个**可运行的合成数据实验**——看“位姿数量与噪声”怎样决定标定误差；
    - 一次**抓取实验协议**与**真机安全红线**。

> **本章的“事实边界”**：硬件事实只取自**官方仓库的 README / 官方文档页**（我逐个读过），并注明出处；我**没有**这套硬件在手，也没有在真机上运行过本章的采集脚本（脚本文件头部有说明）。凡是**型号参数**（负载、精度、续航、重量等）我都**不写**，请以厂商官方文档为准；PiPER-X 的具体信息我没能核实（**待核实**）。

前置阅读：第 9–11 章（实验设计、执行、统计）、第 22 章（真机红线）、第 25 章（底座）。

## 26.1 先画系统图

一个“四足 + 机械臂”的移动操作系统，从软件视角看，是**三条独立的通信链路**加一个**主机**：

```mermaid
flowchart LR
  subgraph Robot["机器人本体"]
    GO2["Unitree GO2<br/>（四足底盘）"]
    ARM["AgileX PiPER<br/>（机械臂 + 夹爪）"]
    CAM["RealSense<br/>D435i / D405"]
  end
  HOST["主机（笔记本或机载计算机）<br/>Ubuntu + ROS 2 / Python"]
  GO2 <-->|"以太网 · DDS（Unitree SDK2）"| HOST
  ARM <-->|"USB-CAN · CAN 总线（piper_sdk）"| HOST
  CAM -->|"USB（librealsense）"| HOST
  HOST --> LOG["记录：rosbag2 / MCAP<br/>+ run 目录（第 10 章）"]
```

要点：

1. **每条链路的“时钟”不同**：DDS 消息有时间戳、CAN 数据你在主机上读到的时间、相机有设备时间戳。**时间同步**是做视觉伺服、数据集采集时最容易被忽视的问题（26.6 记录部分再谈）；
2. **GO2 的运动由它自己的运动服务/低层接口控制，机械臂由 CAN 控制，两者在软件上相互独立**。把机械臂装到四足上，意味着**质心、负载、稳定性、供电与线缆**都会变——这是机械与电气集成问题，**不在本章范围**，请以厂商文档与实测为准（**待核实**：GO2 EDU 的可用负载与供电能力请查宇树官方文档）；
3. **相机装在哪**决定标定的形式：装在末端上是 **eye-in-hand**，装在机身/桅杆上是 **eye-to-hand**。

## 26.2 Unitree GO2：SDK、网络与仿真

### 安装与第一次通信

宇树官方的 Python SDK 仓库 `unitree_sdk2_python`（<https://github.com/unitreerobotics/unitree_sdk2_python>）的 README 写明：依赖 Python ≥ 3.8、`cyclonedds == 0.10.2`、numpy、opencv-python；从源码安装的流程是 clone 后 `pip3 install -e .`；若出现找不到 cyclonedds 的错误，需要先编译安装 cyclonedds（`releases/0.10.x` 分支）并设置 `CYCLONEDDS_HOME`。运行示例前，需要按官方文档配置机器人的网络连接（README 给出的文档入口是 <https://support.unitree.com/home/en/developer/Quick_start>）[^sdk2py]。

`unitree_ros2` 的 README 提供了网络配置的具体做法：用**网线**连接机器人与电脑，把电脑对应网卡的 IPv4 设为**手动**，地址设为 `192.168.123.99`、掩码 `255.255.255.0`；它还说明了与 ROS 2 发行版的对应关系（Ubuntu 20.04 ↔ foxy，Ubuntu 22.04 ↔ humble，且**推荐 humble**；使用 humble 时可以跳过自行编译 cyclonedds 这一步）[^sdk2ros]。

读状态的最小示例（来自 README，`enp2s0` 要换成你自己的网卡名）：

```bash
python3 ./example/high_level/read_highstate.py enp2s0
```

### 高层与低层：别混用，也别在真机上先试低层

README 区分两类接口：**高层**（站立/趴下、速度控制、姿态控制、轨迹跟踪等运动服务）与**低层**（直接读取/下发电机指令）。你的研究如果只是“让四足走到物体附近”，**用高层速度/导航接口即可**；**低层电机控制风险高**，除非你的研究内容就是步态/全身控制，否则不要碰。

### 仿真：unitree_mujoco

`unitree_mujoco`（<https://github.com/unitreerobotics/unitree_mujoco>）是基于 Unitree SDK2 与 MuJoCo 的仿真器。它的 README 说明：用 `unitree_sdk2`、`unitree_ros2`、`unitree_sdk2_python` 开发的控制程序可以接入该仿真器，实现**从仿真到实物的无缝切换**；它提供 C++（推荐）与 Python 两种实现，包含各机型的 MJCF 描述文件和地形生成工具；**当前版本仅支持低层开发**，主要用于控制器的 sim-to-real 验证，支持的消息有 `LowCmd`、`LowState`、`SportModeState` 等；并特别提示：**真机上关闭内置运动控制服务后，`SportModeState` 就读不到了，而仿真器仍保留该消息**——这是仿真与实物的一个差异 [^mujoco]。

**怎么用到研究里**：

1. **先在仿真里把你的软件流水线（订阅/发布、坐标变换、状态机）跑通**——这能抓出一大类“不涉及物理”的 bug；
2. **不要拿仿真成功率当论文结果**：仿真器里的接触、摩擦、传感器噪声与真机不同；**若用仿真结果，要明确标注是仿真**，并说明与真机的差异（第 9、14 章：证据要与主张匹配）；
3. 仿真里**故意注入异常**（目标丢失、深度缺失、通信延迟），测试你的**安全层**。

## 26.3 AgileX PiPER：CAN、SDK 与固件版本

AgileX 的 `piper_sdk`（<https://github.com/agilexrobotics/piper_sdk>）README 要点：

- 安装：`pip3 install piper_sdk`（依赖 `python-can`，版本要求见 README）；
- 该 SDK 通过 **CAN** 总线与机械臂通信；**仅支持机械臂内置的 CAN 模块**；
- 在 Linux 上安装 `can-utils`、`ethtool` 后，SDK 自带 `piper-can` 命令行：`piper-can find` 列出 CAN 模块，`piper-can activate can0 1000000` 激活（**波特率 1000000，README 注明不可更改**）；若同一台电脑插了多个 USB-CAN 模块（例如机械臂和底盘），需要用 `--usb-port` 指定 USB 口并重命名接口；`piper-can find/activate` 只支持 Linux；
- 读取关节信息的最小例子（README 中的写法）：

```python
from piper_sdk import C_PiperInterface

piper = C_PiperInterface(can_name="can0")
piper.ConnectPort()
print(piper.GetArmJointMsgs())
```

- **固件版本坑**：README 注明，`0.0.x` 版本的 SDK 支持固件 V1.5-2 之前的机械臂；示例里的 `C_PiperInterface` 是旧/默认接口，**固件版本 `1.8-8` 及之后需要使用 `C_PiperInterface_V3`**；并且 README 开头提示有新一代 SDK `pyAgxArm`（<https://github.com/agilexrobotics/pyAgxArm>）[^pipersdk]。

> 因此**第一步是查你的机械臂固件版本**，再决定用哪个接口。**我没有你的机械臂的固件信息，也没有核实 PiPER-X 对应的 SDK 与固件情况（待核实）**；请以厂商文档和你手头设备为准。

ROS 方面，`piper_ros`（<https://github.com/agilexrobotics/piper_ros>）提供 ROS 驱动与示例。我读到的 README 安装说明里出现的是 **ROS Noetic** 的命令；**是否有 ROS 2 分支、是否适配你的 Ubuntu/ROS 版本，请直接看仓库的分支与说明（待核实）**。

### 机械臂的使用纪律（建议）

1. **首次上电与使能**：空载、周围无人、手在急停旁，使用厂商推荐的上电/回零流程；
2. **软限位与速度上限写进代码**，不依赖“上层算法不会发错指令”；
3. **记录每次实验的固件版本、SDK 版本、CAN 接口名**（第 10 章环境信息）。

## 26.4 RealSense：D435i 与 D405 怎么分工

librealsense 官方仓库（<https://github.com/realsenseai/librealsense>，原 IntelRealSense/librealsense 现由 realsenseai 维护）的设备表里说明：**D405 是一款短距离立体相机，提供亚毫米级精度，面向近距离计算机视觉**[^librs]。这与“**末端精细抓取**”的场景吻合——腕部相机要看近处的小物体。至于 **D435i**（带 IMU 的 D400 系列）更适合作**机身/场景相机**看较大范围（我没有在官方 README 中核对其具体量程与精度，**参数请以官方数据手册为准**）。

Python 接口：`pip install pyrealsense2`（README 说明另有 beta 包，二者导入名相同，**只装一个**）[^librs]。仓库里的 `examples/rs_capture.py` 是一个采集脚本：**彩色 + 深度（对齐到彩色）+ 内参 + 时间戳**，保存到 run 目录。**这个脚本我没有在真机上运行过**（文件头已说明），只做了语法检查；上机前请用官方的 `realsense-viewer` 确认设备工作正常，并对照官方 Python 示例核对 API。

**近距离深度的常见问题**（第 20 章的假设性例子里出现过）：最小工作距离、边缘/反光/黑色物体处深度缺失、多相机红外干扰。**你的论文如果主打近距离抓取，要在“数据质量”小节里测量并报告深度缺失率**，而不是只说“深度不稳定”。

## 26.5 手眼标定：做一次、验一次、写下来

**问题**：抓取时，相机看到的物体位姿是在**相机系**下的；机械臂需要的是**基座系**下的目标。连接两者的，是**手眼变换**（eye-in-hand：相机相对末端的位姿）。这个变换的误差会**直接变成抓取位置误差**——毫米级物体的抓取，容不得“差不多”。

OpenCV 提供 `cv::calibrateHandEye`：输入多组“末端到基座”位姿和“标定板到相机”位姿，输出“相机到末端”的旋转与平移，并提供 Tsai、Park 等方法（文档：<https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html>，我核对了函数签名与方法枚举）[^opencv]。

### 一个合成数据实验：位姿数量和噪声怎么影响误差

真机标定的难点是**你不知道真值**。所以我写了一个**合成数据实验** `examples/handeye_synthetic.py`：先设定真值手眼变换，生成随机位姿，给“机械臂正解位姿”和“标定板检测位姿”加上噪声，再用 `cv2.calibrateHandEye` 估计，与真值比较。**每个设置重复 50 次随机试验，取中位数**。真实运行输出如下（运行日期 2026-12-09）：

| 噪声（旋转°, 平移 mm） | 位姿数 | 旋转误差中位数（°） | 平移误差中位数（mm） |
|---|---|---|---|
| (0.1, 1.0) | 5 | 0.252 | 2.25 |
| (0.1, 1.0) | 10 | 0.157 | 1.48 |
| (0.1, 1.0) | 20 | 0.102 | 1.06 |
| (0.1, 1.0) | 40 | 0.083 | 0.65 |
| (0.3, 3.0) | 5 | 0.758 | 6.87 |
| (0.3, 3.0) | 10 | 0.472 | 4.40 |
| (0.3, 3.0) | 20 | 0.314 | 3.18 |
| (0.3, 3.0) | 40 | 0.248 | 1.95 |
| (0.5, 5.0) | 5 | 1.253 | 11.44 |
| (0.5, 5.0) | 10 | 0.786 | 7.34 |
| (0.5, 5.0) | 20 | 0.521 | 5.29 |
| (0.5, 5.0) | 40 | 0.414 | 3.26 |

怎么读：

1. **误差大致随输入噪声线性增长**：输入的平移噪声每增大几倍，输出误差也增大几倍；
2. **增加位姿数量有帮助，但边际递减**：从 5 到 20 收益明显，从 20 到 40 就小了（同一噪声下）；
3. **在最差的一档（输入噪声 5 mm 级），即使 40 个位姿，平移误差仍有约 3 mm**——对于几毫米的物体，这已经是**抓取成败的量级**。所以你需要**测量自己系统的真实噪声水平**，再据此判断方法能不能做近距离精细抓取。

> **注意**：这是**仿真**：噪声模型是简单的各向同性高斯，真机还有系统性误差（机械臂绝对定位误差、内参误差、板检测偏差、时间不同步）。这个实验的价值是**帮助你设计标定流程、预判误差量级**，而不是替代真机标定。

### 真机标定流程（建议）

1. 先做**相机内参标定**（或使用设备出厂内参并核验），再做手眼；
2. 采集 **≥ 20 组**位姿（本实验里 20 组之后收益开始变小，这是仿真的观察，不是标准），**姿态要有足够的旋转多样性**（只平移不转动，旋转部分不可观测）；
3. 每次采集**等机械臂静止**后再拍，避免运动模糊与时间不同步；
4. **验证**：留出**不参与标定**的位姿，用标定结果把标定板角点投影到基座系，与“机械臂正解 + 已知板位置”对比；或让末端**触碰**一个已知点，**测量残差**；
5. **报告**：标定误差（均值与分布）、使用的方法（Tsai/Park 等）、位姿数量、验证方式、日期；**每次拆装相机后重做**；
6. 把标定结果文件与**实验 run 目录**一起存档（第 10 章）。

## 26.6 记录：rosbag2 与 MCAP

ROS 2 的 `ros2 bag record` 可以记录指定话题（`ros2 bag record --topics <topic1> <topic2> …`）或全部话题（`-a`）；rosbag2 支持不同的**存储插件**，用 `--storage <storage_id>` 指定；读取时会自动识别存储格式（`.mcap` 或 `.db3`）[^rosbag2]。**MCAP** 是一种常用于机器人领域的日志库和文件格式（<https://github.com/foxglove/mcap>，规范：<https://mcap.dev/spec>）[^mcap]。

建议（经验）：

1. **每次实验一个 bag**，bag 目录名与 run 目录对应；
2. 记录：**相机（彩色、深度、相机信息）、关节状态、末端位姿、四足里程/状态、你自己的状态机/决策话题、成功/失败标注**；
3. **在 bag 之外**保存 `meta.json`：硬件版本、固件、SDK 版本、标定文件哈希、物体与光照描述；
4. **时间戳**：尽量使用 ROS 时间并在 meta 里记录各设备时钟的同步方式；做视觉伺服或数据集采集时，**测量并报告延迟**（例如从相机曝光到控制指令发出的延迟）。时间不同步，会让“数据集”里的观测与动作错位；
5. **成功/失败判据在录制时就标注**（第 8 章），不要事后凭印象。

## 26.7 一次抓取实验的协议模板

下面是一页纸的**实验协议**，用于每个对比条件；数字是**假设性的举例**。

```text
实验：腕部相机近距离抓取 — 方法 A（开环）vs 方法 B（闭环视觉伺服）
日期/地点/操作者：
硬件版本：GO2 固件 ___；PiPER 固件 ___ / SDK ___；RealSense 型号与固件 ___；标定日期 ___，标定验证误差 ___ mm

【对象】物体清单（编号、尺寸、材质、重量）、每个物体的位置 pose 采样方式（随机种子 ___）
【成功判据】抬起 ≥ 5 cm 并保持 ≥ 3 s；检测到掉落则计失败
【试验次数】每个（方法 × 物体）= 30 次（依据第 9 章的功效分析）
【顺序】随机交错（A/B 交替，种子 ___），避免漂移（电量、温度、光照）
【重置流程】物体放回标记点 → 机械臂回 home → 四足回到起始位置 → 等待 ___ s
【安全】急停就位；工作空间无人；速度上限 ___；力/电流阈值 ___
【记录】bag + meta.json + 成功/失败 + 失败类型（感知/规划/执行/接触/其他）+ 视频
【中止条件】出现 ___ 即停止并记录（如：机械臂报警、通信中断、电量 < ___）
```

分析时用第 11 章：Wilson 区间、配对设计时用 McNemar/配对 bootstrap，并报告**失败类型分布**。

## 26.8 真机安全红线（再强调一次）

1. **急停**：任何运动实验，**手在急停上**；
2. **从仿真到空载低速，再到带物体、正常速度**，逐步放开；
3. **四足 + 机械臂的耦合**：机械臂运动会改变整机质心，四足的平衡控制可能受影响；**每一次改变机械臂负载/姿态范围都要重新低速验证**；
4. **线缆**：机械臂运动范围内不要有可能卡住的线缆；
5. **通信中断的行为**：断网/断 CAN 时，机器人应进入安全状态——**你要测试这一点，而不是假设**；
6. **AI 生成的控制代码**：按第 22 章“读懂 → 仿真 → 限位 → 慢速”四关；
7. **实验场地**：留出安全距离，禁止围观者进入工作空间。

## 26.9 清单

- [ ] 我画出了系统图，并知道每条通信链路的时钟与延迟；
- [ ] 我记录了 GO2/PiPER/RealSense 的固件与 SDK 版本，并选对了 PiPER 的接口版本；
- [ ] 我在仿真里验证了软件流水线，并标注了仿真与真机的差异；
- [ ] 我做了手眼标定，并用**留出的位姿**验证了残差，报告了误差；
- [ ] 我的 bag 与 meta 能完整复现实验条件；
- [ ] 每个实验都有一页协议，成功判据事先定义；
- [ ] 安全红线逐条检查。

## 参考与延伸阅读

[^sdk2py]: Unitree Robotics, `unitree_sdk2_python` README：<https://github.com/unitreerobotics/unitree_sdk2_python>（2026-12-09 读取）。
[^sdk2ros]: Unitree Robotics, `unitree_ros2` README：<https://github.com/unitreerobotics/unitree_ros2>（网络配置、ROS 2 版本对应关系）。
[^mujoco]: Unitree Robotics, `unitree_mujoco` README：<https://github.com/unitreerobotics/unitree_mujoco>。
[^pipersdk]: AgileX Robotics, `piper_sdk` README：<https://github.com/agilexrobotics/piper_sdk>（CAN 激活、固件与接口版本说明）。
[^librs]: RealSense, `librealsense` README：<https://github.com/realsenseai/librealsense>（D405 的说明、pyrealsense2 安装）。
[^opencv]: OpenCV 文档，*Camera Calibration and 3D Reconstruction*（含 `calibrateHandEye`）：<https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html>。
[^rosbag2]: ROS 2, `rosbag2` README：<https://github.com/ros2/rosbag2>。
[^mcap]: Foxglove, `mcap`：<https://github.com/foxglove/mcap>。

**延伸阅读**

- 宇树开发者文档入口：<https://support.unitree.com/home/en/developer>（README 引用；本站未逐页核对，**待核实具体内容**）；
- 第 9–11、22、25 章；[工具情报](../tools/index.md)中“机器人实机与数据”“机器人仿真与框架”“机器人感知与抓取”三类。
