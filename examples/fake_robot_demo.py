"""没有机器人也能测试机器人代码：用“假机械臂”替身（配套第 25 章 25.7A 节）。

思路：业务逻辑只依赖一个很窄的接口（Arm）；真机用 PiPER 的实现，测试用 FakeArm。
FakeArm 不模拟动力学，只做两件事：记录收到的每条指令；按“一阶滞后”让关节状态逼近目标，
这样“等待到位”“超时”“首帧是默认值”这类逻辑都能在电脑上测。

运行测试：   python -m pytest fake_robot_demo.py -q
运行演示：   python fake_robot_demo.py
注意：这里的限位数值是示意，不是 PiPER 的真实限位；请换成你手头设备手册上的数值。
"""
import math
from typing import Protocol, Sequence

LIMITS = [(-2.6, 2.6), (0.0, 3.1), (-2.9, 0.0), (-1.7, 1.7), (-1.3, 1.3), (-2.0, 2.0)]  # rad，示意
MAX_STEP = 0.15   # 单次指令相对当前状态的最大变化（rad），示意


class Arm(Protocol):
    def joints(self) -> Sequence[float]: ...
    def send(self, target: Sequence[float]) -> None: ...


class CommandRejected(Exception):
    pass


def check_command(current: Sequence[float], target: Sequence[float]) -> None:
    """守卫：NaN/Inf、关节限位、单步变化量。任何一项不满足就拒绝，且不下发。"""
    if len(target) != len(LIMITS):
        raise CommandRejected(f"关节数不对: {len(target)}")
    for i, (x, (lo, hi)) in enumerate(zip(target, LIMITS)):
        if not math.isfinite(x):
            raise CommandRejected(f"关节{i}: 非有限数 {x}")
        if not lo <= x <= hi:
            raise CommandRejected(f"关节{i}: {x:.3f} 超出限位 [{lo}, {hi}]")
        if abs(x - current[i]) > MAX_STEP:
            raise CommandRejected(f"关节{i}: 单步变化 {abs(x-current[i]):.3f} > {MAX_STEP}")


def guarded_send(arm: Arm, target: Sequence[float]) -> None:
    check_command(arm.joints(), target)
    arm.send(target)


def move_to(arm: Arm, goal: Sequence[float], tol=0.01, max_iters=200):
    """把目标拆成不超过 MAX_STEP 的小步，每步等待到位；返回用掉的步数，超时返回 None。"""
    steps = 0
    for _ in range(max_iters):
        cur = arm.joints()
        if max(abs(g - c) for g, c in zip(goal, cur)) < tol:
            return steps
        nxt = [c + max(-MAX_STEP, min(MAX_STEP, g - c)) for g, c in zip(goal, cur)]
        guarded_send(arm, nxt)
        steps += 1
    return None


class FakeArm:
    """替身：记录指令；状态按一阶滞后逼近最近一次目标；可注入“卡住”（不响应指令）。"""
    def __init__(self, start=None, lag=0.5, stuck=False):
        self._q = list(start if start is not None else [0.0, 1.0, -1.0, 0.0, 0.0, 0.0])
        self._target = list(self._q)
        self.lag, self.stuck, self.log = lag, stuck, []

    def joints(self):
        if not self.stuck:
            self._q = [q + self.lag * (t - q) for q, t in zip(self._q, self._target)]
        return list(self._q)

    def send(self, target):
        self.log.append(list(target))
        self._target = list(target)


# ---------------- 测试（pytest） ----------------
def test_guard_rejects_out_of_limit_and_sends_nothing():
    arm = FakeArm()
    try:
        guarded_send(arm, [0.0, 1.0, -1.0, 0.0, 0.0, 9.0])
        assert False, "应当拒绝"
    except CommandRejected:
        pass
    assert arm.log == []          # 被拒绝的指令一条都不能到达机械臂


def test_guard_rejects_nan_and_big_step():
    arm = FakeArm()
    for bad in ([float("nan"), 1.0, -1.0, 0.0, 0.0, 0.0], [0.5, 1.0, -1.0, 0.0, 0.0, 0.0]):
        try:
            guarded_send(arm, bad); assert False
        except CommandRejected:
            pass
    assert arm.log == []


def test_move_to_reaches_goal_in_small_steps():
    arm = FakeArm()
    steps = move_to(arm, [0.6, 1.4, -1.4, 0.3, 0.2, -0.3])
    assert steps is not None
    assert all(max(abs(a - b) for a, b in zip(s1, s0)) <= MAX_STEP + 1e-9
               for s0, s1 in zip([arm.log[0]] + arm.log, arm.log))   # 每步都不超过上限


def test_move_to_times_out_when_arm_is_stuck():
    arm = FakeArm(stuck=True)
    assert move_to(arm, [0.6, 1.4, -1.4, 0.3, 0.2, -0.3], max_iters=20) is None


if __name__ == "__main__":
    arm = FakeArm()
    n = move_to(arm, [0.6, 1.4, -1.4, 0.3, 0.2, -0.3])
    print(f"到位，用了 {n} 步，共下发 {len(arm.log)} 条指令，最大单步 "
          f"{max(max(abs(a-b) for a,b in zip(s1,s0)) for s0,s1 in zip(arm.log,arm.log[1:])):.3f} rad")
    print("卡住的替身：", move_to(FakeArm(stuck=True), [0.6, 1.4, -1.4, 0.3, 0.2, -0.3], max_iters=20))
    try:
        guarded_send(FakeArm(), [0, 1, -1, 0, 0, 9.0])
    except CommandRejected as e:
        print("拒绝：", e)
