# -*- coding: utf-8 -*-
"""测试集评测 + 模型对比可视化"""
import os, json, shutil, sys
import cv2
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = r"E:/study/OpenCV_lab/bigwork"
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

for f in [r"C:/Windows/Fonts/simhei.ttf", r"C:/Windows/Fonts/msyh.ttc"]:
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams['font.sans-serif'] = [font_manager.FontProperties(fname=f).get_name()]
        break
plt.rcParams['axes.unicode_minus'] = False

MODELS = {'yolov8n': os.path.join(ROOT, 'runs', 'yolov8n_fog', 'weights', 'best.pt'),
          'yolov8s': os.path.join(ROOT, 'runs', 'yolov8s_fog', 'weights', 'best.pt')}
CN = {'car': '轿车', 'bus': '客车', 'truck': '货车', 'motorcycle': '摩托车'}


def main():
    from ultralytics import YOLO
    results = {}
    for name, w in MODELS.items():
        if not os.path.exists(w):
            print('skip', name); continue
        m = YOLO(w)
        r = m.val(data=os.path.join(ROOT, 'data', 'fog_vehicle', 'data.yaml'),
                  split='test', imgsz=640, batch=32, device=0, workers=0, verbose=False)
        d = dict(names=list(r.names))
        for k in ['precision', 'recall', 'map50', 'map']:
            d[k] = float(getattr(r.box, {'precision': 'mp', 'recall': 'mr'}.get(k, k)))
        per = {}
        for i, c in r.names.items():
            per[c] = dict(P=float(r.box.p[i]), R=float(r.box.r[i]),
                          map50=float(r.box.ap50[i]), map=float(r.box.ap[i]))
        d['per_class'] = per
        d['speed'] = {k: float(v) for k, v in r.speed.items()}
        d['params'] = sum(p.numel() for p in m.model.parameters())
        results[name] = d
        print(name, 'mAP50=%.4f mAP50-95=%.4f P=%.4f R=%.4f' % (d['map50'], d['map'], d['precision'], d['recall']))

    json.dump(results, open(os.path.join(ROOT, 'data', 'eval_results.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)

    # ---------- 对比柱状图 ----------
    if len(results) == 2:
        names = list(results)
        metrics = ['precision', 'recall', 'map50', 'map']
        labels = ['精确率 P', '召回率 R', 'mAP@0.5', 'mAP@0.5:0.95']
        x = np.arange(len(metrics)); wdt = 0.35
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for i, n in enumerate(names):
            v = [results[n][k] for k in metrics]
            b = ax.bar(x + (i - 0.5) * wdt, v, wdt, label=n, color=['#4C72B0', '#DD8452'][i])
            ax.bar_label(b, fmt='%.3f', fontsize=8)
        ax.set_xticks(x); ax.set_xticklabels(labels)
        ax.set_ylim(0, 1.0); ax.legend(); ax.grid(axis='y', alpha=0.3)
        ax.set_title('两种规模模型在测试集上的性能对比')
        plt.tight_layout(); plt.savefig(os.path.join(FIG, 'fig_model_compare.png'), dpi=200); plt.close()

        cls = list(results[names[0]]['per_class'])
        x = np.arange(len(cls))
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for i, n in enumerate(names):
            v = [results[n]['per_class'][c]['map50'] for c in cls]
            b = ax.bar(x + (i - 0.5) * wdt, v, wdt, label=n, color=['#4C72B0', '#DD8452'][i])
            ax.bar_label(b, fmt='%.3f', fontsize=8)
        ax.set_xticks(x); ax.set_xticklabels([CN[c] for c in cls])
        ax.set_ylim(0, 1.0); ax.legend(); ax.grid(axis='y', alpha=0.3)
        ax.set_title('各类别 mAP@0.5 对比')
        plt.tight_layout(); plt.savefig(os.path.join(FIG, 'fig_class_compare.png'), dpi=200); plt.close()

    # ---------- 检测效果可视化 ----------
    best = max(results, key=lambda k: results[k]['map50'])
    m = YOLO(MODELS[best])
    tdir = os.path.join(ROOT, 'data', 'fog_vehicle', 'images', 'test')
    imgs = sorted(os.listdir(tdir))
    pick = imgs[:: max(1, len(imgs) // 6)][:6]
    fig, axes = plt.subplots(2, 3, figsize=(12, 8))
    for ax, fn in zip(axes.ravel(), pick):
        r = m.predict(os.path.join(tdir, fn), imgsz=640, conf=0.25, device=0,
                      workers=0, verbose=False)[0]
        im = cv2.cvtColor(r.plot(), cv2.COLOR_BGR2RGB)
        ax.imshow(im); ax.axis('off')
        ax.set_title(fn[:26], fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, 'fig_detect_vis.png'), dpi=200); plt.close()

    for src, dst in [(os.path.join(ROOT, 'runs', 'yolov8n_fog', 'results.png'), 'fig_train_curves_v8n.png'),
                     (os.path.join(ROOT, 'runs', 'yolov8s_fog', 'results.png'), 'fig_train_curves_v8s.png'),
                     (os.path.join(ROOT, 'runs', 'yolov8s_fog', 'confusion_matrix_normalized.png'), 'fig_confusion_v8s.png'),
                     (os.path.join(ROOT, 'runs', 'yolov8n_fog', 'BoxPR_curve.png'), 'fig_pr_v8n.png'),
                     (os.path.join(ROOT, 'runs', 'yolov8s_fog', 'BoxPR_curve.png'), 'fig_pr_v8s.png')]:
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(FIG, dst))
    print('figures:', sorted(os.listdir(FIG)))


if __name__ == '__main__':
    main()
