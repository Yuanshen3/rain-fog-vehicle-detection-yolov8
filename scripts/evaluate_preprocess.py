# -*- coding: utf-8 -*-
"""预处理对比实验评测：原图 / CLAHE / DCP 三种流水线（均用 YOLOv8n）

对每个变体在其各自的测试集（与训练同预处理）上评测，输出：
  data/preprocess_results.json
  figures/fig_preprocess_compare.png   三方案总体指标对比
  figures/fig_preprocess_vis.png       同一图像三方案检测效果
  控制台打印预处理耗时（用于 FPS 分析）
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
CN = {'car': '轿车', 'bus': '客车', 'truck': '货车', 'motorcycle': '摩托车'}

VARIANTS = [
    ('original', '原图', 'fog_vehicle', 'runs/yolov8n_fog/weights/best.pt'),
    ('clahe', 'CLAHE', 'fog_vehicle_clahe', 'runs/yolov8n_fog_clahe/weights/best.pt'),
    ('dcp', 'DCP去雾', 'fog_vehicle_dcp', 'runs/yolov8n_fog_dcp/weights/best.pt'),
]

for f in [r"C:/Windows/Fonts/simhei.ttf", r"C:/Windows/Fonts/msyh.ttc"]:
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams['font.sans-serif'] = [font_manager.FontProperties(fname=f).get_name()]
        break
plt.rcParams['axes.unicode_minus'] = False


def main():
    from ultralytics import YOLO
    results = {}
    for key, cn, ds, run in VARIANTS:
        w = os.path.join(ROOT, run)
        if not os.path.exists(w):
            print('skip', key); continue
        m = YOLO(w)
        r = m.val(data=os.path.join(ROOT, 'data', ds, 'data.yaml'),
                  split='test', imgsz=640, batch=32, device=0, workers=0, verbose=False)
        d = dict(P=float(r.box.mp), R=float(r.box.mr),
                 map50=float(r.box.map50), map=float(r.box.map),
                 speed={k: float(v) for k, v in r.speed.items()})
        d['per_class'] = {c: dict(P=float(r.box.p[i]), R=float(r.box.r[i]),
                                  map50=float(r.box.ap50[i]), map=float(r.box.ap[i]))
                          for i, c in r.names.items()}
        results[key] = d
        print(key, 'mAP50=%.4f mAP50-95=%.4f P=%.4f R=%.4f' %
              (d['map50'], d['map'], d['P'], d['R']))

    # 预处理耗时（100 张测试图实测）
    sys_p = os.path.join(ROOT, "scripts")
    if sys_p not in __import__('sys').path:
        __import__('sys').path.insert(0, sys_p)
    import preprocess as pp
    tdir = os.path.join(ROOT, 'data', 'fog_vehicle', 'images', 'test')
    files = sorted(os.listdir(tdir))[:100]
    for key, fn in [('clahe', pp.apply_clahe), ('dcp', pp.dehaze_dcp)]:
        t0 = time.time()
        for f in files:
            img = pp.imread_cn(os.path.join(tdir, f))
            fn(img)
        results[key]['prep_ms'] = (time.time() - t0) / len(files) * 1000
    results['original']['prep_ms'] = 0.0
    print('预处理耗时/图:', {k: round(results[k].get('prep_ms', 0), 1) for k in results})

    json.dump(results, open(os.path.join(ROOT, 'data', 'preprocess_results.json'), 'w',
                            encoding='utf-8'), ensure_ascii=False, indent=2)

    # ---------- 总体指标对比图 ----------
    keys = [k for k, *_ in VARIANTS if k in results]
    labels = [cn for k, cn, *_ in VARIANTS if k in results]
    metrics = [('P', '精确率 P'), ('R', '召回率 R'), ('map50', 'mAP@0.5'), ('map', 'mAP@0.5:0.95')]
    x = np.arange(len(metrics)); wdt = 0.26
    colors = ['#4C72B0', '#55A868', '#C44E52']
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for i, k in enumerate(keys):
        v = [results[k][m] for m, _ in metrics]
        b = ax.bar(x + (i - 1) * wdt, v, wdt, label=labels[i], color=colors[i])
        ax.bar_label(b, fmt='%.3f', fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels([l for _, l in metrics])
    ax.set_ylim(0, 1.0); ax.legend(); ax.grid(axis='y', alpha=0.3)
    ax.set_title('三种预处理流水线的检测性能对比（YOLOv8n，测试集）')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, 'fig_preprocess_compare.png'), dpi=200); plt.close()

    # ---------- 定性对比：同一测试图三种流水线的检测结果 ----------
    best_m = {k: YOLO(os.path.join(ROOT, run)) for k, cn, ds, run in VARIANTS if k in results}
    imgs = sorted(os.listdir(os.path.join(ROOT, 'data', 'fog_vehicle', 'images', 'test')))
    # 选一张检出目标较多的图
    pick, best_n = imgs[0], -1
    for f in imgs[::10]:
        n = len(best_m['original'].predict(
            os.path.join(ROOT, 'data', 'fog_vehicle', 'images', 'test', f),
            imgsz=640, conf=0.25, device=0, workers=0, verbose=False)[0].boxes)
        if n > best_n:
            best_n, pick = n, f
    panels = []
    for k, cn, ds, run in VARIANTS:
        if k not in results:
            continue
        p = os.path.join(ROOT, 'data', ds, 'images', 'test', pick)
        r = best_m[k].predict(p, imgsz=640, conf=0.25, device=0, workers=0, verbose=False)[0]
        panels.append((cn, r.plot()))
    fig, axes = plt.subplots(1, len(panels), figsize=(5 * len(panels), 4.2))
    for ax, (cn, im) in zip(np.atleast_1d(axes), panels):
        ax.imshow(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); ax.axis('off'); ax.set_title(cn)
    plt.suptitle('同一路段图像在三种流水线下的检测结果', fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, 'fig_preprocess_vis.png'), dpi=200); plt.close()
    print('saved figures')


if __name__ == '__main__':
    main()
