"""手眼标定的“验证”实验（合成数据，不需要硬件）：配套第 26 章 26.7A 节。

要点：标定板固定不动时，不论末端在哪个位姿，
    T_base_board = T_base_ee · X · T_cam_board
都应是同一个矩阵（X 是待标定的手眼变换）。所以可以用“一批没参与标定的位姿”，
算出每个位姿下的 T_base_board，看它们彼此散得多开——这就是验证残差。

本脚本回答三个问题（每格重复 100 次随机试验，取中位数）：
  A. OpenCV 的五种方法在同一批数据上差多少？
  B. 标定时姿态旋转范围太小（只晃一点点）会怎样？
  C. “板在基座系下的散布”这个验证残差，能不能分辨几毫米的标定误差？（会有噪声底）

运行：python handeye_validate.py        需要 numpy、scipy、opencv-python(-headless)
这是仿真：噪声是各向同性高斯，真机还有系统误差。结论是“怎样设计流程”，不是真机精度。
"""
import cv2
import numpy as np
try:
    cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_SILENT)   # 旋转范围太小时 OpenCV 会打印大量“informative motions”警告
except Exception:
    pass
from scipy.spatial.transform import Rotation as R

X_TRUE = None


def T(rot, t):
    M = np.eye(4); M[:3, :3] = rot; M[:3, 3] = t
    return M


def rand_rot(rng, max_deg):
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    return R.from_rotvec(v * np.deg2rad(rng.uniform(0, max_deg))).as_matrix()


def noisy(Tm, rng, rot_deg, trans_mm):
    n = T(R.from_rotvec(rng.normal(size=3) * np.deg2rad(rot_deg) / np.sqrt(3)).as_matrix(),
          rng.normal(size=3) * trans_mm / 1000 / np.sqrt(3))
    return Tm @ n


X_TRUE = T(R.from_euler("xyz", [5, -10, 90], degrees=True).as_matrix(), [0.03, 0.0, 0.05])
T_BASE_BOARD = T(R.from_euler("xyz", [180, 0, 0], degrees=True).as_matrix(), [0.40, 0.0, 0.0])


def make_poses(n, rng, max_rot_deg, rot_noise, trans_noise):
    """返回 n 组 (T_base_ee, T_cam_board)，均带噪声。"""
    out = []
    while len(out) < n:
        pos = np.array([0.40, 0.0, 0.35]) + rng.uniform([-0.12, -0.12, -0.08], [0.12, 0.12, 0.08])
        look = R.from_euler("xyz", [180, 0, 0], degrees=True).as_matrix() @ rand_rot(rng, max_rot_deg)
        Tg = T(look, pos)
        Tc = np.linalg.inv(Tg @ X_TRUE) @ T_BASE_BOARD
        if Tc[2, 3] < 0.1:
            continue
        out.append((noisy(Tg, rng, rot_noise, trans_noise), noisy(Tc, rng, rot_noise, trans_noise)))
    return out


def calibrate(poses, method):
    Rg = [p[0][:3, :3] for p in poses]; tg = [p[0][:3, 3:] for p in poses]
    Rt = [p[1][:3, :3] for p in poses]; tt = [p[1][:3, 3:] for p in poses]
    Rx, tx = cv2.calibrateHandEye(Rg, tg, Rt, tt, method=method)
    return T(Rx, tx.ravel())


def err_vs_truth(X):
    dr = np.rad2deg(R.from_matrix(X[:3, :3].T @ X_TRUE[:3, :3]).magnitude())
    dt = np.linalg.norm(X[:3, 3] - X_TRUE[:3, 3]) * 1000
    return dr, dt


def board_spread_mm(X, poses):
    """验证残差：各位姿下算出的 T_base_board 的平移，相对其平均值的均方根散布（毫米）。"""
    P = np.array([(Tg @ X @ Tc)[:3, 3] for Tg, Tc in poses])
    return np.sqrt(((P - P.mean(0)) ** 2).sum(1).mean()) * 1000


METHODS = {"TSAI": cv2.CALIB_HAND_EYE_TSAI, "PARK": cv2.CALIB_HAND_EYE_PARK,
           "HORAUD": cv2.CALIB_HAND_EYE_HORAUD, "ANDREFF": cv2.CALIB_HAND_EYE_ANDREFF,
           "DANIILIDIS": cv2.CALIB_HAND_EYE_DANIILIDIS}

if __name__ == "__main__":
    RN, TN, REP = 0.3, 3.0, 100   # 噪声：0.3°、3 mm（示意，请换成你自己测得的水平）
    print(f"噪声 ({RN}°, {TN} mm)，每格 {REP} 次随机试验，取中位数\n")

    print("A. 同一批数据（20 个标定位姿，旋转范围 35°）上，五种方法的误差")
    print("方法        | 旋转误差(°) | 平移误差(mm)")
    for name, m in METHODS.items():
        res = []
        for s in range(REP):
            rng = np.random.default_rng(s)
            X = calibrate(make_poses(20, rng, 35, RN, TN), m)
            res.append(err_vs_truth(X))
        res = np.array(res)
        print(f"{name:<11} | {np.median(res[:,0]):9.3f}   | {np.median(res[:,1]):9.2f}")

    print("\nB/C. 标定位姿的旋转范围 vs 误差，以及两种验证方式（TSAI，20 个标定位姿，另取 20 个验证位姿）")
    print("标定旋转范围 | 真实平移误差(mm) | 用标定位姿自检的散布(mm) | 用旋转多样的新位姿验证的散布(mm)")
    for max_rot in [5, 15, 35]:
        e_t, s_in, s_out = [], [], []
        for s in range(REP):
            rng = np.random.default_rng(1000 + s)
            train = make_poses(20, rng, max_rot, RN, TN)
            valid = make_poses(20, rng, 35, RN, TN)
            X = calibrate(train, cv2.CALIB_HAND_EYE_TSAI)
            e_t.append(err_vs_truth(X)[1]); s_in.append(board_spread_mm(X, train)); s_out.append(board_spread_mm(X, valid))
        print(f"{max_rot:>6}°      | {np.median(e_t):10.2f}       | {np.median(s_in):14.2f}           | {np.median(s_out):14.2f}")
