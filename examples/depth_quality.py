"""第 26 章示例：给深度相机做“数据质量”体检——有效像素率与平面拟合残差。

用法一（实测）：把 D405/D435i 正对一块平整的板（例如标定板背面），在不同距离各存一帧深度图
（.npy，单位米；rs_capture.py 保存的深度乘以 depth_scale 即可），然后：
    python examples/depth_quality.py depth_15cm.npy depth_30cm.npy ...
用法二（演示）：不带参数运行，用合成数据演示指标怎么算、怎么读。
指标：
  - 有效率 fill rate：ROI 内深度 > 0 的像素比例（0 表示无效/缺失）；
  - 平面拟合 RMSE：对 ROI 内有效点做最小二乘平面拟合，残差的均方根（毫米）。
只依赖 numpy。
"""
import sys
import numpy as np

def plane_rmse(depth, fx=430.0, fy=430.0, cx=None, cy=None, roi=0.5):
    h, w = depth.shape
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    r0, r1 = int(h * (1 - roi) / 2), int(h * (1 + roi) / 2)
    c0, c1 = int(w * (1 - roi) / 2), int(w * (1 + roi) / 2)
    z = depth[r0:r1, c0:c1]
    v, u = np.mgrid[r0:r1, c0:c1]
    valid = z > 0
    fill = valid.mean()
    if valid.sum() < 100:
        return fill, float("nan")
    zz = z[valid]; x = (u[valid] - cx) * zz / fx; y = (v[valid] - cy) * zz / fy
    A = np.c_[x, y, np.ones_like(x)]
    coef, *_ = np.linalg.lstsq(A, zz, rcond=None)
    res = zz - A @ coef
    return fill, float(np.sqrt(np.mean(res ** 2)) * 1000)

def synth(dist_m, noise_mm, hole_frac, seed):
    """合成一张正对平面的深度图：噪声随距离设定，并随机挖掉一部分像素模拟缺失。"""
    rng = np.random.default_rng(seed)
    d = np.full((240, 320), dist_m) + rng.normal(0, noise_mm / 1000, (240, 320))
    d[rng.random((240, 320)) < hole_frac] = 0.0
    return d

if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        fill, rmse = plane_rmse(np.load(f))
        print(f"{f}: 有效率 {fill:.1%}  平面拟合 RMSE {rmse:.2f} mm")
else:
    print("演示（合成数据，噪声与缺失比例是随意设定的，不代表任何真实相机）")
    for dist, noise, hole in [(0.15, 0.3, 0.01), (0.30, 0.8, 0.03), (0.50, 2.0, 0.08), (0.05, 1.0, 0.40)]:
        fill, rmse = plane_rmse(synth(dist, noise, hole, seed=int(dist * 100)))
        print(f"距离 {dist*100:4.0f} cm: 有效率 {fill:.1%}  平面拟合 RMSE {rmse:.2f} mm")
