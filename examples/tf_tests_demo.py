"""第 22 章示例：用几条“性质测试”抓出看起来合理的坐标变换 bug。
场景：把腕部相机坐标系下的点 p_cam 变换到机械臂基座系：p_base = T_base_ee · T_ee_cam · p_cam。
下面有三个实现：一个正确，两个是常见错误（AI 草稿和手写代码里都很常见）：
  buggy_order：矩阵乘法顺序写反（T_ee_cam · T_base_ee）；
  buggy_inv：  手眼标定给出的是 T_cam_ee（相机←末端），却当成 T_ee_cam 直接用，没有求逆。
四条测试：恒等、纯平移、往返（变换后再逆变换回到原点）、与手算的已知例子对拍。
运行: python tf_tests_demo.py   只依赖 numpy。
"""
import numpy as np

def rot_z(deg):
    a = np.deg2rad(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

def make_T(R, t):
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = t; return T

def inv_T(T):
    R, t = T[:3, :3], T[:3, 3]
    return make_T(R.T, -R.T @ t)

def apply(T, p):
    return (T @ np.append(p, 1.0))[:3]

# 三个实现：输入 T_base_ee（正运动学）、标定结果 T_cam_ee（注意方向！）、相机系下的点
def correct(T_base_ee, T_cam_ee, p_cam):
    return apply(T_base_ee @ inv_T(T_cam_ee), p_cam)

def buggy_order(T_base_ee, T_cam_ee, p_cam):
    return apply(inv_T(T_cam_ee) @ T_base_ee, p_cam)

def buggy_inv(T_base_ee, T_cam_ee, p_cam):
    return apply(T_base_ee @ T_cam_ee, p_cam)

def tests(f):
    res = {}
    I = np.eye(4); p = np.array([0.01, -0.02, 0.15])         # 相机前方 15 cm 的点（米）
    # 1 恒等：两个变换都是单位阵时，点不变
    res["恒等"] = np.allclose(f(I, I, p), p)
    # 2 纯平移：末端在基座系 (0.3, 0, 0.2)，相机与末端重合 → 点只平移
    T1 = make_T(np.eye(3), [0.3, 0, 0.2])
    res["纯平移"] = np.allclose(f(T1, I, p), p + [0.3, 0, 0.2])
    # 3 往返：用同一组变换把基座系结果再变回相机系，应回到原点
    T_be = make_T(rot_z(30), [0.3, 0.1, 0.2]); T_ce = make_T(rot_z(-90), [0.0, 0.05, -0.03])
    q = f(T_be, T_ce, p)
    back = apply(inv_T(T_be @ inv_T(T_ce)), q)
    res["往返"] = np.allclose(back, p)
    # 4 已知例子（手算）：末端绕 z 转 90° 位于 (0.5,0,0)；相机系 = 末端系沿末端 x 平移 0.1 m
    #   即 T_ee_cam = 平移(0.1,0,0)，标定给出 T_cam_ee = 平移(-0.1,0,0)
    #   相机系点 (0,0,0) 在末端系为 (0.1,0,0)，旋转 90° 后在基座系为 (0.5, 0.1, 0)
    T_be2 = make_T(rot_z(90), [0.5, 0, 0]); T_ce2 = make_T(np.eye(3), [-0.1, 0, 0])
    res["手算对拍"] = np.allclose(f(T_be2, T_ce2, np.zeros(3)), [0.5, 0.1, 0.0])
    return res

for name, f in [("correct", correct), ("buggy_order", buggy_order), ("buggy_inv", buggy_inv)]:
    r = tests(f)
    print(f"{name:<12} " + "  ".join(f"{k}:{'通过' if v else '失败'}" for k, v in r.items()))
