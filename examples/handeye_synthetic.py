"""手眼标定（eye-in-hand）的合成数据实验：不需要硬件，就能看清“位姿数量与噪声”如何影响标定误差。

做法：
1. 设定真值 X = T_cam2gripper（相机在末端坐标系下的位姿）和固定标定板在基座下的位姿；
2. 随机采样 N 个末端位姿，算出每个位姿下“标定板在相机下的位姿”；
3. 给末端位姿（来自机械臂正解）和标定板位姿（来自 PnP）加噪声；
4. 用 OpenCV 的 cv2.calibrateHandEye 估计 X，与真值比较（旋转误差/度，平移误差/毫米）。

需要：numpy, scipy, opencv-python（或 opencv-python-headless）
运行：python handeye_synthetic.py
这是仿真，真机上的误差还会受到：机械臂绝对定位误差、相机内参误差、标定板检测误差、时间同步等影响。
"""
import cv2
import numpy as np
from scipy.spatial.transform import Rotation as R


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


def run(n_poses, rot_noise_deg, trans_noise_mm, seed, method=cv2.CALIB_HAND_EYE_TSAI):
    rng = np.random.default_rng(seed)
    X_true = T(R.from_euler("xyz", [5, -10, 90], degrees=True).as_matrix(), [0.03, 0.0, 0.05])  # cam in gripper
    T_base_target = T(R.from_euler("xyz", [180, 0, 0], degrees=True).as_matrix(), [0.40, 0.0, 0.0])
    Rg, tg, Rt, tt = [], [], [], []
    while len(Rg) < n_poses:
        # 末端位姿：在标定板上方一个区域内随机，朝向大致“看向”标定板并加大幅度随机旋转
        pos = np.array([0.40, 0.0, 0.35]) + rng.uniform([-0.12, -0.12, -0.08], [0.12, 0.12, 0.08])
        look = R.from_euler("xyz", [180, 0, 0], degrees=True).as_matrix() @ rand_rot(rng, 35)
        T_base_grip = T(look, pos)
        T_cam_target = np.linalg.inv(T_base_grip @ X_true) @ T_base_target
        if T_cam_target[2, 3] < 0.1:    # 标定板必须在相机前方
            continue
        Tg = noisy(T_base_grip, rng, rot_noise_deg, trans_noise_mm)      # 正解误差
        Tc = noisy(T_cam_target, rng, rot_noise_deg, trans_noise_mm)     # 板位姿检测误差
        Rg.append(Tg[:3, :3]); tg.append(Tg[:3, 3:])
        Rt.append(Tc[:3, :3]); tt.append(Tc[:3, 3:])
    Rx, tx = cv2.calibrateHandEye(Rg, tg, Rt, tt, method=method)
    dR = R.from_matrix(Rx.T @ X_true[:3, :3]).magnitude()
    return np.rad2deg(dR), np.linalg.norm(tx.ravel() - X_true[:3, 3]) * 1000


if __name__ == "__main__":
    print("噪声(旋转°, 平移mm) | 位姿数 | 旋转误差中位数(°) | 平移误差中位数(mm)   [每格 50 次随机试验]")
    for rn, tn in [(0.1, 1.0), (0.3, 3.0), (0.5, 5.0)]:
        for n in [5, 10, 20, 40]:
            res = np.array([run(n, rn, tn, s) for s in range(50)])
            print(f"({rn:.1f}, {tn:.1f})          | {n:>4}  | {np.median(res[:,0]):8.3f}        | {np.median(res[:,1]):8.2f}")
