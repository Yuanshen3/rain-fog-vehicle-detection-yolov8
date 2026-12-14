# -*- coding: utf-8 -*-
import os, collections
D2 = r"D:/Edge浏览器下载/Object Detect.v1i.yolov8"
NAMES2 = ['Animal','Bicycle','Boat','Bus','CNG','Car','Fog','Fresh','Motorbike','Night',
          'Pedestrian','Person','Rain','Road light','RoadLight','Scooter','Traffic Light',
          'Traffic Sign','Train','Truck','objects','sand','snow']
stat = collections.defaultdict(lambda: [0,0,0])  # cls -> [count, fullimg, total_w*h]
for s in ["train","valid","test"]:
    ld = os.path.join(D2,s,"labels")
    for fn in os.listdir(ld):
        for line in open(os.path.join(ld,fn), encoding='utf-8'):
            p=line.split()
            if len(p)<5: continue
            c=int(float(p[0])); w=float(p[3]); h=float(p[4])
            st=stat[NAMES2[c]]; st[0]+=1
            if w>0.98 and h>0.98: st[1]+=1
            st[2]+=w*h
for k,(n,full,area) in sorted(stat.items(), key=lambda kv:-kv[1][0]):
    print(f"{k:16s} n={n:6d} fullimg={full:5d} ({full/n*100:5.1f}%) meanArea={area/n:.3f}")
