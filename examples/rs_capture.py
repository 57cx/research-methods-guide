"""RealSense（D435i / D405 等）采集：彩色 + 深度（对齐到彩色）+ 时间戳，保存到 run 目录。

【状态】我没有在真实设备上运行过这个脚本，只做了语法检查（py_compile）。
上机前请对照 librealsense 的 Python 文档与示例核对 API；先用 realsense-viewer 确认相机与分辨率可用。

需要：pip install pyrealsense2 numpy opencv-python
用法：python rs_capture.py --out runs/rs_test --n 30 --width 640 --height 480 --fps 30
保存：color_XXXX.png、depth_XXXX.png（uint16，单位 = depth_scale 米/单位）、meta.json（含内参、depth_scale、时间戳）
"""
import argparse, json, os, time
import numpy as np
import cv2
import pyrealsense2 as rs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    pipe, cfg = rs.pipeline(), rs.config()
    cfg.enable_stream(rs.stream.depth, a.width, a.height, rs.format.z16, a.fps)
    cfg.enable_stream(rs.stream.color, a.width, a.height, rs.format.bgr8, a.fps)
    profile = pipe.start(cfg)
    depth_scale = profile.get_device().first_depth_sensor().get_depth_scale()
    align = rs.align(rs.stream.color)            # 把深度对齐到彩色
    intr = profile.get_stream(rs.stream.color).as_video_stream_profile().get_intrinsics()
    meta = {"depth_scale_m_per_unit": depth_scale,
            "color_intrinsics": {"fx": intr.fx, "fy": intr.fy, "ppx": intr.ppx, "ppy": intr.ppy,
                                 "width": intr.width, "height": intr.height, "model": str(intr.model),
                                 "coeffs": list(intr.coeffs)},
            "frames": []}
    try:
        for _ in range(30):                      # 丢弃前几十帧，等自动曝光稳定
            pipe.wait_for_frames()
        for i in range(a.n):
            frames = align.process(pipe.wait_for_frames())
            d, c = frames.get_depth_frame(), frames.get_color_frame()
            if not d or not c:
                continue
            cv2.imwrite(os.path.join(a.out, f"color_{i:04d}.png"), np.asanyarray(c.get_data()))
            cv2.imwrite(os.path.join(a.out, f"depth_{i:04d}.png"), np.asanyarray(d.get_data()))  # uint16
            meta["frames"].append({"i": i, "device_ts_ms": c.get_timestamp(), "host_ts": time.time()})
    finally:
        pipe.stop()
    json.dump(meta, open(os.path.join(a.out, "meta.json"), "w"), ensure_ascii=False, indent=2)
    print("saved", len(meta["frames"]), "frames to", a.out)


if __name__ == "__main__":
    main()
