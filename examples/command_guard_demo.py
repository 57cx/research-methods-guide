"""真机前的“指令守卫”示例：所有关节目标在发给机械臂之前，先过一层与 AI/业务代码无关的检查。
检查项：NaN/Inf、疑似单位错误（角度当弧度）、关节限位、单步变化量（等价于速度上限）。
注意：LIMITS 里的数值是**示例占位值**，不是任何真实机械臂的参数；请替换为你的机械臂官方手册/SDK 中的数值。
用法: python examples/command_guard_demo.py
"""
import math

LIMITS = [(-2.6, 2.6), (0.0, 3.1), (-2.9, 0.0), (-1.7, 1.7), (-1.2, 1.2), (-2.0, 2.0)]  # 示例占位值（rad）
MAX_STEP = 0.05   # 每个控制周期允许的最大关节变化（rad），示例值
TWO_PI = 2 * math.pi

class GuardError(Exception):
    pass

def check(target, current):
    if len(target) != len(LIMITS):
        raise GuardError(f"关节数不对：{len(target)} != {len(LIMITS)}")
    for i, q in enumerate(target):
        if not math.isfinite(q):
            raise GuardError(f"J{i+1} 不是有限数：{q}")
        if abs(q) > TWO_PI:
            raise GuardError(f"J{i+1}={q:.2f} 超过 2π，疑似把角度当成了弧度")
        lo, hi = LIMITS[i]
        if not lo <= q <= hi:
            raise GuardError(f"J{i+1}={q:.3f} 超出限位 [{lo}, {hi}]")
    steps = max(abs(t - c) for t, c in zip(target, current))
    n = max(1, math.ceil(steps / MAX_STEP))
    # 不直接跳到目标，而是切成 n 段线性插值，每段不超过 MAX_STEP
    return [[c + (t - c) * k / n for t, c in zip(target, current)] for k in range(1, n + 1)]

def ai_written_ik_stub():
    """模拟一段 AI 生成的代码：内部用角度计算，返回时忘了转弧度。"""
    return [10.0, 45.0, -30.0, 0.0, 20.0, 0.0]

if __name__ == "__main__":
    current = [0.0, 0.5, -0.5, 0.0, 0.0, 0.0]
    cases = {
        "AI 代码返回角度值": ai_written_ik_stub(),
        "转换成弧度后": [math.radians(x) for x in ai_written_ik_stub()],
        "含 NaN（例如深度缺失导致 IK 失败）": [0.1, float("nan"), -0.4, 0, 0, 0],
        "J3 越过上限": [0.0, 0.6, 0.3, 0.0, 0.0, 0.0],
    }
    for name, tgt in cases.items():
        try:
            traj = check(tgt, current)
            print(f"[通过] {name}：切成 {len(traj)} 段下发，首段 {[round(x, 3) for x in traj[0]]}")
        except GuardError as e:
            print(f"[拒绝] {name}：{e}")
