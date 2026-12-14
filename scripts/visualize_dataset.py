# -*- coding: utf-8 -*-
"""数据集统计与样例可视化（供论文第3章插图）"""
import os, json, random, collections
import cv2
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = r"E:/study/OpenCV_lab/bigwork"
DS = os.path.join(ROOT, "data", "fog_vehicle")
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

# 中文字体
for f in [r"C:/Windows/Fonts/simhei.ttf", r"C:/Windows/Fonts/msyh.ttc"]:
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams['font.sans-serif'] = [font_manager.FontProperties(fname=f).get_name()]
        break
plt.rcParams['axes.unicode_minus'] = False

UNIFIED = ['car', 'bus', 'truck', 'motorcycle']
CN = {'car': '轿车', 'bus': '客车', 'truck': '货车', 'motorcycle': '摩托车'}

meta = json.load(open(os.path.join(ROOT, "data", "dataset_meta.json"), encoding='utf-8'))

# ---------- 图1: 类别分布(训练集) ----------
stats = collections.defaultdict(collections.Counter)
for s in ['train', 'val', 'test']:
    d = os.path.join(DS, 'labels', s)
    for fn in os.listdir(d):
        for line in open(os.path.join(d, fn), encoding='utf-8'):
            p = line.split()
            if len(p) >= 5:
                stats[s][UNIFIED[int(float(p[0]))]] += 1

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
labels = [CN[c] for c in UNIFIED]
v = [stats['train'][c] for c in UNIFIED]
bars = axes[0].bar(labels, v, color='#4C72B0')
axes[0].set_title('(a) 训练集各类别实例数')
for b, n in zip(bars, v):
    axes[0].text(b.get_x() + b.get_width() / 2, n, str(n), ha='center', va='bottom', fontsize=9)

sizes = [meta['splits'][k] for k in ['train', 'val', 'test']]
axes[1].pie(sizes, labels=['训练集', '验证集', '测试集'], autopct='%1.1f%%',
            colors=['#4C72B0', '#DD8452', '#55A868'], startangle=90)
axes[1].set_title('(b) 数据集划分比例')
plt.tight_layout()
plt.savefig(os.path.join(FIG, 'fig_dataset_stat.png'), dpi=200)
plt.close()

# ---------- 图2: 框尺寸分布 ----------
ws, hs = [], []
d = os.path.join(DS, 'labels', 'train')
for fn in os.listdir(d):
    for line in open(os.path.join(d, fn), encoding='utf-8'):
        p = line.split()
        if len(p) >= 5:
            ws.append(float(p[3]) * 640)
            hs.append(float(p[4]) * 640)
ws, hs = np.array(ws), np.array(hs)
plt.figure(figsize=(6, 4))
plt.hist2d(np.log2(ws + 1), np.log2(hs + 1), bins=30, cmap='Blues')
plt.colorbar(label='实例数')
plt.xlabel('log2(宽/像素)')
plt.ylabel('log2(高/像素)')
plt.title('训练集标注框尺寸分布')
plt.tight_layout()
plt.savefig(os.path.join(FIG, 'fig_box_size.png'), dpi=200)
plt.close()

# ---------- 图3: 样例图(带标注框) ----------
random.seed(7)
COLORS = [(60, 76, 231), (82, 168, 104), (221, 132, 82), (153, 82, 221)]
samples = []
for s in ['train', 'val', 'test']:
    imgs = os.listdir(os.path.join(DS, 'images', s))
    random.shuffle(imgs)
    for fn in imgs[:2]:
        samples.append((s, fn))

fig, axes = plt.subplots(2, 3, figsize=(12, 8))
for ax, (s, fn) in zip(axes.ravel(), samples):
    im = cv2.imread(os.path.join(DS, 'images', s, fn))
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    h, w = im.shape[:2]
    lp = os.path.join(DS, 'labels', s, os.path.splitext(fn)[0] + '.txt')
    for line in open(lp, encoding='utf-8'):
        p = line.split()
        c = int(float(p[0]))
        x1 = int((float(p[1]) - float(p[3]) / 2) * w); y1 = int((float(p[2]) - float(p[4]) / 2) * h)
        x2 = int((float(p[1]) + float(p[3]) / 2) * w); y2 = int((float(p[2]) + float(p[4]) / 2) * h)
        cv2.rectangle(im, (x1, y1), (x2, y2), COLORS[c], 2)
        cv2.putText(im, CN[UNIFIED[c]], (x1, max(y1 - 4, 12)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLORS[c], 1)
    ax.imshow(im)
    ax.set_title(f'[{s}] ' + fn[:24], fontsize=8)
    ax.axis('off')
plt.tight_layout()
plt.savefig(os.path.join(FIG, 'fig_samples.png'), dpi=200)
plt.close()

print("saved:", os.listdir(FIG))
print("train stats:", dict(stats['train']), "val:", dict(stats['val']), "test:", dict(stats['test']))
print(f"box size: w median={np.median(ws):.1f}px h median={np.median(hs):.1f}px  small(<32px)={np.mean(np.minimum(ws,hs)<32)*100:.1f}%")
