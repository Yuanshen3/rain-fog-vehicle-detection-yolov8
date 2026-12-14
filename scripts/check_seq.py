# -*- coding: utf-8 -*-
import os, re, collections
D1 = r"D:/Edge浏览器下载/foggy.v1i.yolov8/test/images"
pref = collections.Counter()
frames = collections.defaultdict(list)
for fn in os.listdir(D1):
    m = re.match(r'(.+?)_frame_(\d+)', fn)
    if m:
        pref[m.group(1)] += 1
        frames[m.group(1)].append(int(m.group(2)))
    else:
        pref['<no-frame-pattern>'] += 1
print("foggy.v1i 视频序列数:", len(pref))
for k,v in pref.most_common(20): print(f"  {k}: {v} frames")
D2 = r"D:/Edge浏览器下载/Object Detect.v1i.yolov8"
names = []
for s in ["train","valid","test"]:
    d = os.path.join(D2,s,"images")
    names += os.listdir(d)
print("\nObject Detect 文件名样例:", names[:3])
p2 = collections.Counter()
for fn in names:
    m = re.match(r'(.+?)_(?:jpg|png|jpeg)\.rf\.', fn)
    if m: p2[m.group(1)] += 1
    else: p2['<other>'] += 1
print("Object Detect 前缀数:", len(p2))
for k,v in p2.most_common(8): print(f"  {k}: {v}")
