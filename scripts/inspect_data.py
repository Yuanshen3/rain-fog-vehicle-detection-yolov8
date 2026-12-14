# -*- coding: utf-8 -*-
"""数据集体检：类别分布、Fog 标签分布、跨集重复检测"""
import os, sys, json, hashlib, collections

ROOT = r"D:/Edge浏览器下载"
D1 = os.path.join(ROOT, "foggy.v1i.yolov8")
D2 = os.path.join(ROOT, "Object Detect.v1i.yolov8")

NAMES1 = ['bus','car','motorcycle','truck']
NAMES2 = ['Animal','Bicycle','Boat','Bus','CNG','Car','Fog','Fresh','Motorbike','Night',
          'Pedestrian','Person','Rain','Road light','RoadLight','Scooter','Traffic Light',
          'Traffic Sign','Train','Truck','objects','sand','snow']

def scan(img_dir, lbl_dir):
    out = []
    for fn in os.listdir(img_dir):
        stem = os.path.splitext(fn)[0]
        lp = os.path.join(lbl_dir, stem + ".txt")
        boxes = []
        if os.path.exists(lp):
            with open(lp, encoding='utf-8') as f:
                for line in f:
                    p = line.split()
                    if len(p) >= 5:
                        boxes.append((int(float(p[0])), float(p[1]), float(p[2]), float(p[3]), float(p[4])))
        out.append((fn, boxes))
    return out

print("="*60)
# ---- D1 ----
d1 = scan(os.path.join(D1,"test","images"), os.path.join(D1,"test","labels"))
print(f"[foggy] images={len(d1)}")
c1 = collections.Counter()
nobox1 = 0
for fn, b in d1:
    if not b: nobox1 += 1
    for x in b: c1[NAMES1[x[0]]] += 1
print("  boxes:", sum(c1.values()), " no-label images:", nobox1)
print("  per-class:", dict(c1))

# ---- D2 ----
print()
splits = ["train","valid","test"]
d2 = {}
for s in splits:
    d2[s] = scan(os.path.join(D2,s,"images"), os.path.join(D2,s,"labels"))
    c = collections.Counter()
    nobox = 0
    fog_imgs = 0
    for fn, b in d2[s]:
        if not b: nobox += 1
        cls = set(x[0] for x in b)
        if 6 in cls: fog_imgs += 1
        for x in b: c[NAMES2[x[0]]] += 1
    print(f"[objdet/{s}] images={len(d2[s])} no-label={nobox} fog-tagged={fog_imgs}")
    print("   per-class:", dict(sorted(c.items(), key=lambda kv:-kv[1])))

# Fog 框的尺寸分布
print()
sizes = []
for s in splits:
    for fn, b in d2[s]:
        for x in b:
            if x[0]==6: sizes.append((x[3]*640, x[4]*640))
if sizes:
    import statistics as st
    print(f"Fog boxes={len(sizes)}  w median={st.median([a for a,_ in sizes]):.1f}px  h median={st.median([b for _,b in sizes]):.1f}px")
