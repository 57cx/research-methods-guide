"""command_guard_demo.py 的回归测试：把“曾经出过的 bug”固定成测试。
运行: python -m pytest examples/test_command_guard.py -q
"""
import math, os, sys
import pytest
sys.path.insert(0, os.path.dirname(__file__))
from command_guard_demo import check, GuardError, MAX_STEP, LIMITS

CUR = [0.0, 0.5, -0.5, 0.0, 0.0, 0.0]

def test_degrees_are_rejected():          # 回归：AI 代码忘了把角度转成弧度
    with pytest.raises(GuardError, match="2π"):
        check([10.0, 45.0, -30.0, 0.0, 20.0, 0.0], CUR)

def test_nan_is_rejected():               # 回归：深度缺失导致逆解返回 NaN
    with pytest.raises(GuardError):
        check([0.1, float("nan"), -0.4, 0, 0, 0], CUR)

def test_limits_are_enforced():
    lo, hi = LIMITS[2]
    with pytest.raises(GuardError, match="限位"):
        check([0.0, 0.6, hi + 0.01, 0.0, 0.0, 0.0], CUR)

def test_wrong_joint_count():
    with pytest.raises(GuardError):
        check([0.0] * 5, CUR)

def test_interpolation_respects_max_step_and_ends_at_target():
    tgt = [math.radians(x) for x in (10.0, 45.0, -30.0, 0.0, 20.0, 0.0)]
    traj = check(tgt, CUR)
    prev = CUR
    for wp in traj:
        assert max(abs(a - b) for a, b in zip(wp, prev)) <= MAX_STEP + 1e-12
        prev = wp
    assert all(abs(a - b) < 1e-12 for a, b in zip(traj[-1], tgt))

def test_small_degree_values_slip_through():
    """已知局限：若 AI 代码把 1° 误写成 1.0（其实是 1 rad ≈ 57°），守卫无法识别——它在限位内。
    这条测试把局限写清楚：单位错误必须在 IK 函数自己的单元测试里抓。"""
    assert check([0.0, 0.5, -0.5, 0.0, 1.0, 0.0], CUR)
