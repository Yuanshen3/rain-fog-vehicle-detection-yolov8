# -*- coding: utf-8 -*-
"""
推理端预处理串联实验（数字图像处理 × 深度学习）：
同一个已训练模型（yolov8n_fog），测试图像分别经过
  A) 原图直接检测
  B) CLAHE 自适应直方图均衡 → 检测
  C) 暗通道先验去雾 → 检测
三种流水线，比较检测结果差异。

输出：data/pipeline_results.json + figures/fig_pipeline_compare.png + fig_pipeline_vis.png
"""
import os, json, time
import cv2
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = r"E:/study/OpenCV_lab/bigwork"
FIG = os.path.join(ROOT, "figures")

VARIANTS = [
    ('original', '原图直接检测', 'fog_vehicle'),
    ('clahe', 'CLAHE增强后检测', 'fog_vehicle_clahe'),
    ('dcp', '暗通道去雾后检测', 'fog_vehicle_dcp'),
]
MODEL = os.path.join(ROOT, 'runs', 'yolov8n_fog', 'weights', 'best.pt')

for f in [r"C:/Windows/Fonts/simhei.ttf", r"C:/Windows/Fonts/msyh.ttc"]:
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams['font.sans-serif'] = [font_manager.FontProperties(fname=f).get_name()]
        break
plt.rcParams['axes.unicode_minus'] = False


def main():
    from ultralytics import YOLO
    model = YOLO(MODEL)
    results = {}
    for key, cn, ds in VARIANTS:
        r = model.val(data=os.path.join(ROOT, 'data', ds, 'data.yaml'),
                      split='test', imgsz=640, batch=32, device=0, workers=0, verbose=False)
        results[key] = dict(P=float(r.box.mp), R=float(r.box.mr),
                            map50=float(r.box.map50), map=float(r.box.map))
        print(f"{cn}: mAP50={results[key]['map50']:.4f}  mAP50-95={results[key]['map']:.4f}  "
              f"P={results[key]['P']:.4f}  R={results[key]['R']:.4f}")
    json.dump(results, open(os.path.join(ROOT, 'data', 'pipeline_results.json'), 'w',
                            encoding='utf-8'), ensure_ascii=False, indent=2)

    # ---------- 柱状图 ----------
    labels = [cn for _, cn, _ in VARIANTS]
    metrics = [('P', '精确率 P'), ('R', '召回率 R'), ('map50', 'mAP@0.5'), ('map', 'mAP@0.5:0.95')]
    x = np.arange(len(metrics)); wdt = 0.26
    colors = ['#4C72B0', '#55A868', '#C44E52']
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for i, (k, _, _) in enumerate(VARIANTS):
        b = ax.bar(x + (i - 1) * wdt, [results[k][m] for m, _ in metrics],
                   wdt, label=labels[i], color=colors[i])
        ax.bar_label(b, fmt='%.3f', fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels([l for _, l in metrics])
    ax.set_ylim(0, 1.0); ax.legend(); ax.grid(axis='y', alpha=0.3)
    ax.set_title('预处理接入推理端：三种串联流水线检测性能对比（同一模型）')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, 'fig_pipeline_compare.png'), dpi=200); plt.close()

    # ---------- 定性对比：同一路段三种流水线 ----------
    tdir = os.path.join(ROOT, 'data', 'fog_vehicle', 'images', 'test')
    imgs = sorted(os.listdir(tdir))
    pick, best_n = imgs[0], -1
    for f in imgs[::10]:
        n = len(model.predict(os.path.join(tdir, f), imgsz=640, conf=0.25,
                              device=0, workers=0, verbose=False)[0].boxes)
        if n > best_n:
            best_n, pick = n, f
    panels = []
    for k, cn, ds in VARIANTS:
        r = model.predict(os.path.join(ROOT, 'data', ds, 'images', 'test', pick),
                          imgsz=640, conf=0.25, device=0, workers=0, verbose=False)[0]
        panels.append((cn + f' ({len(r.boxes)}目标)', r.plot()))
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    for ax, (cn, im) in zip(axes, panels):
        ax.imshow(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); ax.axis('off'); ax.set_title(cn, fontsize=10)
    plt.suptitle('同一路段图像：三种串联流水线的检测结果', fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, 'fig_pipeline_vis.png'), dpi=200); plt.close()
    print('saved figures')


if __name__ == '__main__':
    main()
