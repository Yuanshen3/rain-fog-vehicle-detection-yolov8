# -*- coding: utf-8 -*-
"""
雾天车辆检测演示（数字图像处理 → YOLO 串联流水线）
模型：本项目训练的 YOLOv8n（4 类：car/bus/truck/motorcycle）

流水线：输入图像 --[可选预处理: CLAHE增强 / 暗通道去雾]--> YOLOv8 检测

用法（在 bigwork 目录下，命令行运行）：
    # 1. 摄像头实时检测，左右并排对比「原图检测 | 去雾后检测」
    python scripts/demo.py --source 0 --preprocess side

    # 2. 摄像头实时检测，走暗通道去雾流水线
    python scripts/demo.py --source 0 --preprocess dcp

    # 3. 视频文件，CLAHE 增强 + 检测（结果存 output/demo_video.mp4）
    python scripts/demo.py --source 视频.mp4 --preprocess clahe --save

    # 4. 单张图片 / 整个文件夹（结果存 output/）
    python scripts/demo.py --source 图片.jpg --preprocess dcp
    python scripts/demo.py --source 图片文件夹

    # 不弹窗只保存：加 --noshow；ESC/Q 退出
"""
import argparse
import os
import time

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output")
DEFAULT_WEIGHTS = os.path.join(ROOT, "runs", "yolov8n_fog", "weights", "best.pt")

_cn = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))


def imread_cn(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)


def imwrite_cn(path, img):
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 95])
    buf.tofile(path)


# ------------------------------------------------------------ 数字图像处理模块
def prep_none(bgr):
    return bgr


def prep_clahe(bgr):
    """CLAHE 自适应直方图均衡（LAB 空间 L 通道）"""
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    lab[..., 0] = _cn.apply(lab[..., 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def _boxfilter(img, r):
    return cv2.boxFilter(img, -1, (2 * r + 1, 2 * r + 1), borderType=cv2.BORDER_REFLECT)


def prep_dcp(bgr, radius=15, omega=0.95, t0=0.1):
    """暗通道先验去雾（He et al. 2009，导向滤波细化透射率）"""
    img = bgr.astype(np.float64) / 255.0
    dark = cv2.erode(img.min(axis=2), np.ones((radius, radius), np.uint8))
    flat = dark.ravel()
    k = max(int(flat.size * 0.001), 1)
    idx = np.argpartition(flat, -k)[-k:]
    mask = np.zeros(dark.shape, np.bool_)
    mask.ravel()[idx] = True
    A = img[mask].mean(axis=0)
    t = 1.0 - omega * (img / A).min(axis=2)
    gray = img.mean(axis=2)
    mi = _boxfilter(gray, 40); mp = _boxfilter(t, 40)
    corr = _boxfilter(gray * t, 40)
    a = (corr - mi * mp) / (_boxfilter(gray * gray, 40) - mi * mi + 1e-3)
    b = mp - a * mi
    t_ref = np.clip(_boxfilter(a, 40) * gray + _boxfilter(b, 40), t0, 1.0)
    J = (img - A) / t_ref[..., None] + A
    return np.clip(J * 255, 0, 255).astype(np.uint8)


PREP = {'none': prep_none, 'clahe': prep_clahe, 'dcp': prep_dcp}


def detect(model, frame, conf):
    """流水线：预处理 -> YOLO 检测 -> 画框。返回 (画框图, 预处理图, 目标数)"""
    res = model.predict(frame, imgsz=640, conf=conf, verbose=False)[0]
    return res.plot(), frame, len(res.boxes)


def label(im, text, n):
    cv2.putText(im, f"{text}  objects:{n}", (10, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    return im


def run_frame_pair(model, frame, mode, conf):
    """按模式产生一帧展示画面"""
    if mode == 'side':                      # 并排：原图 | CLAHE | DCP
        panels = []
        for name, fn in [('original', prep_none), ('CLAHE', prep_clahe), ('DCP', prep_dcp)]:
            plot, _, n = detect(model, fn(frame.copy()), conf)
            panels.append(label(plot, name, n))
        h = 360
        panels = [cv2.resize(p, (int(p.shape[1] * h / p.shape[0]), h)) for p in panels]
        return np.hstack(panels)
    if mode in PREP:                        # 单一流水线
        plot, _, n = detect(model, PREP[mode](frame.copy()), conf)
        return label(plot, f"pipeline:{mode}", n)
    plot, _, n = detect(model, frame, conf)  # none
    return label(plot, "original", n)


def run_image(model, path, args):
    frame = imread_cn(path)
    if frame is None:
        print("无法读取:", path); return
    im = run_frame_pair(model, frame, args.preprocess, args.conf)
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, "demo_" + os.path.basename(path))
    imwrite_cn(dst, im)
    print(f"{os.path.basename(path)} -> {dst}")
    if not args.noshow:
        cv2.imshow("fog demo", im); cv2.waitKey(0); cv2.destroyAllWindows()


def run_video(model, source, args):
    cap = cv2.VideoCapture(0 if source == "0" else source)
    if not cap.isOpened():
        print("无法打开视频源:", source); return
    name = "camera" if source == "0" else os.path.splitext(os.path.basename(source))[0]
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    size = (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    writer = None
    if args.save:
        os.makedirs(OUT, exist_ok=True)
        writer = cv2.VideoWriter(os.path.join(OUT, f"demo_{name}_{args.preprocess}.mp4"),
                                 cv2.VideoWriter_fourcc(*"mp4v"), fps, size)
    t0, fid = time.time(), 0
    print("运行中：ESC/Q 退出" + ("，结果保存到 output/" if args.save else ""))
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        fid += 1
        im = run_frame_pair(model, frame, args.preprocess, args.conf)
        if writer:
            writer.write(cv2.resize(im, size))
        if not args.noshow:
            fps_now = fid / (time.time() - t0)
            cv2.putText(im, f"FPS {fps_now:.1f}", (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv2.imshow("fog vehicle demo (ESC to quit)", im)
            if cv2.waitKey(1) & 0xFF in (27, ord('q')):
                break
    cap.release()
    if writer:
        writer.release()
    cv2.destroyAllWindows()
    print(f"处理 {fid} 帧，平均 {fid / (time.time() - t0):.1f} FPS")


def main():
    ap = argparse.ArgumentParser(description="雾天车辆检测演示（预处理+YOLO 串联流水线）")
    ap.add_argument("--source", default="0", help="0=摄像头 / 视频路径 / 图片路径 / 图片文件夹")
    ap.add_argument("--weights", default=DEFAULT_WEIGHTS)
    ap.add_argument("--preprocess", default="none",
                    choices=["none", "clahe", "dcp", "side"],
                    help="none=原图直接检测 clahe=直方图增强 dcp=暗通道去雾 side=三种并排对比")
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--save", action="store_true", help="保存视频检测结果到 output/")
    ap.add_argument("--noshow", action="store_true")
    args = ap.parse_args()

    from ultralytics import YOLO
    model = YOLO(args.weights)

    src = args.source
    if src == "0" or os.path.splitext(src)[1].lower() in (".mp4", ".avi", ".mov", ".mkv"):
        run_video(model, src, args)
    elif os.path.isdir(src):
        exts = (".jpg", ".jpeg", ".png", ".bmp")
        for f in sorted(os.listdir(src)):
            if f.lower().endswith(exts):
                run_image(model, os.path.join(src, f), args)
    elif os.path.isfile(src):
        run_image(model, src, args)
    else:
        print("source 不存在:", src)


if __name__ == "__main__":
    main()
