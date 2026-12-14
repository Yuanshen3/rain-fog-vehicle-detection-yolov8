# -*- coding: utf-8 -*-
"""
预处理流水线：对 fog_vehicle 数据集生成两个增强/去雾版本
  A) fog_vehicle        原图（已有，实验 A）
  B) fog_vehicle_clahe  CLAHE 自适应直方图均衡（LAB 空间 L 通道）
  C) fog_vehicle_dcp    暗通道先验去雾（He et al.，导向滤波细化透射率）

三者共用同一套 labels 与划分，仅图像像素不同 → 对比实验唯一变量是预处理。
"""
import os
import sys
import shutil
import time
import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "fog_vehicle")
SPLITS = ["train", "val", "test"]


def imread_cn(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)


def imwrite_cn(path, img, ext=".jpg"):
    ok, buf = cv2.imencode(ext, img, [cv2.IMWRITE_JPEG_QUALITY, 95])
    buf.tofile(path)
    return ok


# ---------------------------------------------------------------- CLAHE
_clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))


def apply_clahe(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    lab[..., 0] = _clahe.apply(lab[..., 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


# ---------------------------------------------------------------- 暗通道先验
def boxfilter(img, r):
    """均值盒滤波（与 cv2.boxFilter 等价的快速实现）"""
    return cv2.boxFilter(img, -1, (2 * r + 1, 2 * r + 1), borderType=cv2.BORDER_REFLECT)


def guided_filter(I, p, r=40, eps=1e-3):
    """灰度引导滤波（He 快速算法，纯 OpenCV 实现）"""
    mean_I = boxfilter(I, r)
    mean_p = boxfilter(p, r)
    corr_Ip = boxfilter(I * p, r)
    var_I = corr_Ip - mean_I * mean_I
    cov_Ip = corr_Ip - mean_I * mean_p
    a = cov_Ip / (var_I + eps)
    b = mean_p - a * mean_I
    mean_a = boxfilter(a, r)
    mean_b = boxfilter(b, r)
    return mean_a * I + mean_b


def dehaze_dcp(bgr, radius=15, omega=0.95, t0=0.1):
    """暗通道先验去雾。返回 (去雾图, 平均透射率)"""
    img = bgr.astype(np.float64) / 255.0
    # 1) 暗通道：min 通道再做 min 滤波（erode 实现）
    dark = cv2.erode(img.min(axis=2), np.ones((radius, radius), np.uint8))
    # 2) 估计大气光 A：暗通道最亮的前 0.1% 像素位置上取原图亮度均值
    flat = dark.ravel()
    k = max(int(flat.size * 0.001), 1)
    idx = np.argpartition(flat, -k)[-k:]
    mask = np.zeros(dark.shape, np.bool_)
    mask.ravel()[idx] = True
    A = img[mask].mean(axis=0)                      # (3,)
    # 3) 粗透射率 + 导向滤波细化（以灰度图为引导）
    t = 1.0 - omega * (img / A).min(axis=2)
    gray = img.mean(axis=2)
    t_ref = np.clip(guided_filter(gray, t, r=40, eps=1e-3), t0, 1.0)
    # 4) 恢复场景辐射
    J = (img - A) / t_ref[..., None] + A
    J = np.clip(J * 255, 0, 255).astype(np.uint8)
    return J, float(t_ref.mean())


def process(src_dir, dst_dir, fn):
    files = sorted(os.listdir(src_dir))
    t0, tsum = time.time(), 0.0
    tstats = []
    os.makedirs(dst_dir, exist_ok=True)
    for i, f in enumerate(files):
        img = imread_cn(os.path.join(src_dir, f))
        if img is None:
            print("skip unreadable:", f)
            continue
        ts = time.time()
        out = fn(img)
        tsum += time.time() - ts
        if isinstance(out, tuple):
            out, tmean = out
            tstats.append(tmean)
        stem = os.path.splitext(f)[0]
        imwrite_cn(os.path.join(dst_dir, stem + ".jpg"), out)
        if (i + 1) % 300 == 0:
            print(f"  {i + 1}/{len(files)}  单图 {tsum / (i + 1) * 1000:.0f} ms")
    if tstats:
        print(f"  平均透射率: {np.mean(tstats):.3f} (min {np.min(tstats):.3f} / max {np.max(tstats):.3f})")
    return len(files), tsum / max(len(files), 1)


def build_variant(name, fn):
    dst_root = os.path.join(ROOT, "data", name)
    total, per = 0, 0.0
    for s in SPLITS:
        n, p = process(os.path.join(SRC, "images", s),
                       os.path.join(dst_root, "images", s), fn)
        total += n
        per += p
        # labels 与划分直接软链接语义：复制标签，保证各版本自包含
        dst_lbl = os.path.join(dst_root, "labels", s)
        if os.path.exists(dst_lbl):
            shutil.rmtree(dst_lbl)
        shutil.copytree(os.path.join(SRC, "labels", s), dst_lbl)
    # data.yaml 指向新目录
    yaml = (f"# {name} (preprocessed from fog_vehicle)\n"
            f"path: {dst_root}\ntrain: images/train\nval: images/val\ntest: images/test\n"
            "nc: 4\nnames: ['car', 'bus', 'truck', 'motorcycle']\n")
    with open(os.path.join(dst_root, "data.yaml"), "w", encoding="utf-8") as f:
        f.write(yaml)
    print(f"[{name}] 共 {total} 图, 平均 {per * 1000:.0f} ms/图 -> {dst_root}")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "clahe"):
        build_variant("fog_vehicle_clahe", apply_clahe)
    if which in ("all", "dcp"):
        build_variant("fog_vehicle_dcp", dehaze_dcp)
    print("DONE")
