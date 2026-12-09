"""第 10 章示例：多传感器时间戳对齐检查（合成数据，只用标准库）。

场景（示意）：腕部相机 30 Hz，图像的 header 时间戳是曝光时刻，但到达记录端有约 40 ms 延迟；
关节状态 200 Hz。另有一台机器的时钟比记录端快 120 ms（两台机器没做时钟同步）。
脚本演示三件事：
 1. 用“接收时间”配对 vs 用“header 时间戳”配对，会差多少；
 2. 两台机器时钟不同步时，配对误差是什么样子；
 3. 怎样从数据里发现问题：看最近邻时间差的分布。
运行: python examples/sync_check_demo.py
"""
import bisect, random, statistics

random.seed(0)
T = 10.0  # 记录 10 秒

def stream(rate, jitter, start=0.0):
    t, out = start, []
    while t < T:
        out.append(t + random.gauss(0, jitter))
        t += 1.0 / rate
    return sorted(out)

def nearest_gap(ts_a, ts_b):
    """对 a 的每个时间戳，找 b 中最近的一个，返回时间差（a - b，秒）。"""
    gaps = []
    for t in ts_a:
        i = bisect.bisect_left(ts_b, t)
        cands = [ts_b[j] for j in (i - 1, i) if 0 <= j < len(ts_b)]
        b = min(cands, key=lambda x: abs(x - t))
        gaps.append(t - b)
    return gaps

def summary(name, gaps):
    ms = [g * 1000 for g in gaps]
    ms_abs = sorted(abs(x) for x in ms)
    p95 = ms_abs[int(0.95 * (len(ms_abs) - 1))]
    print(f"{name:<34} 中位数 {statistics.median(ms):+7.1f} ms   |差| 95 分位 {p95:6.1f} ms")

cam_stamp = stream(30, 0.001)                                       # 曝光时刻（header.stamp）
cam_recv = [t + 0.040 + abs(random.gauss(0, 0.008)) for t in cam_stamp]  # 到达记录端的时刻
joint = stream(200, 0.0005)                                          # 关节状态，记录端本机时钟

print("情形 1：同一台机器，比较两种配对方式")
summary("  用 header 时间戳配对", nearest_gap(cam_stamp, joint))
summary("  用接收时间配对（含约 40 ms 延迟）", nearest_gap(cam_recv, joint))
true_shift = [r - s for r, s in zip(cam_recv, cam_stamp)]
print(f"  接收时间比曝光时刻平均晚 {statistics.mean(true_shift)*1000:.1f} ms —— 配对“看起来很近”，但配上的是错的关节状态")

print("情形 2：相机在另一台机器上，时钟快 120 ms，未同步")
cam_other = [t + 0.120 for t in cam_stamp]
summary("  用 header 时间戳配对（时钟未同步）", nearest_gap(cam_other, joint))
print("  最近邻差值很小，并不能证明对齐正确：高频流总能找到一个“最近”的样本")

print("情形 3：用一个共同事件检查（例如夹爪闭合同时出现在关节数据和图像里）")
event_true = 5.000  # 夹爪真实闭合时刻（记录端时钟）
def first_after(ts, t0):
    return next(t for t in ts if t >= t0)
ev_joint = first_after(joint, event_true)                 # 关节数据里夹爪电流突变的第一帧
ev_cam_synced = first_after(cam_stamp, event_true)        # 图像里第一次看到夹爪闭合的帧（同一时钟）
ev_cam_unsynced = first_after(cam_other, event_true + 0.120)  # 相机机器时钟快 120 ms
print(f"  已同步：事件时刻差 {(ev_cam_synced - ev_joint)*1000:+.0f} ms（不超过一帧图像间隔约 33 ms）")
print(f"  未同步：事件时刻差 {(ev_cam_unsynced - ev_joint)*1000:+.0f} ms  <- 明显超过一帧间隔，暴露出时钟偏差")
