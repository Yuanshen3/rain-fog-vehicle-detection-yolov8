# -*- coding: utf-8 -*-
"""五种配置综合对比图（原图基线 / 推理端两种 / 训练端两种）"""
import os, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = r"E:/study/OpenCV_lab/bigwork"
res = json.load(open(os.path.join(ROOT, "data", "pipeline_results.json"), encoding="utf-8"))

for f in [r"C:/Windows/Fonts/simhei.ttf", r"C:/Windows/Fonts/msyh.ttc"]:
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams['font.sans-serif'] = [font_manager.FontProperties(fname=f).get_name()]
        break
plt.rcParams['axes.unicode_minus'] = False

configs = [
    ('原图（基线）', 'original', '#4C72B0'),
    ('推理端CLAHE', 'clahe', '#DD8452'),
    ('推理端DCP', 'dcp', '#C44E52'),
    ('训练端CLAHE', 'clahe_train', '#55A868'),
    ('训练端DCP', 'dcp_train', '#8172B3'),
]
labels = [c[0] for c in configs]
m50 = [res[k]['map50'] for _, k, _ in configs]
m5095 = [res[k]['map'] for _, k, _ in configs]
x = np.arange(len(configs)); w = 0.38
fig, ax = plt.subplots(figsize=(9.5, 4.8))
b1 = ax.bar(x - w / 2, m50, w, label='mAP@0.5', color='#4C72B0')
b2 = ax.bar(x + w / 2, m5095, w, label='mAP@0.5:0.95', color='#DD8452')
for b in (b1, b2):
    ax.bar_label(b, fmt='%.3f', fontsize=8)
base = res['original']['map50']
ax.axhline(base, ls='--', c='gray', lw=1)
ax.text(4.35, base + 0.005, '基线 mAP@0.5', fontsize=8, color='gray')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=9)
ax.set_ylim(0, 0.62)
ax.legend(); ax.grid(axis='y', alpha=0.3)
ax.set_title('图像预处理与检测器融合方式对比（YOLOv8n，测试集）')
plt.tight_layout()
plt.savefig(os.path.join(ROOT, "figures", "fig_preprocess_all.png"), dpi=200)
print("saved fig_preprocess_all.png")
