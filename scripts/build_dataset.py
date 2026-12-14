# -*- coding: utf-8 -*-
"""
构建「雾天车辆检测」统一数据集。

数据来源
--------
1) foggy.v1i.yolov8  (Roboflow: hoang-bao-minh/foggy-yp1jt, v1)
   实际是混合恶劣天气集：行车记录仪视频帧 + foggy/haze/mist/sand_storm/snow_storm/rain_storm/dusttornado
   本项目只保留雾类（视频帧 + foggy + haze + mist），剔除沙尘/雪/雨/尘卷风。

2) Object Detect.v1i.yolov8 (Roboflow: object-detection-in-weather-condition/object-detect-suc57, v1)
   23 类，其中 Fog/Night/Rain/snow/sand/Fresh 是整图（640x640）场景标签，不是目标框。
   本项目用 Fog 整图标签作为「雾天」筛选条件，只保留含 Fog 标签的图，并丢弃全部场景类框。

类别统一为 4 类车辆：0 car / 1 bus / 2 truck / 3 motorcycle
（foggy.v1i 只标注车辆，若保留行人/标志等类别会造成系统性漏标，故取两集标注范围的交集。）

划分策略（防数据泄漏）
--------------------
- 视频帧按「视频编号」整段划分，同一段视频不同时出现在 train/val/test；
- 其余图片先做精确去重(md5)与近似去重(dHash)，再按 8:1:1 随机划分。
"""
import os, re, sys, json, shutil, hashlib, random, collections

ROOT = r"D:/Edge浏览器下载"
D1 = os.path.join(ROOT, "foggy.v1i.yolov8")
D2 = os.path.join(ROOT, "Object Detect.v1i.yolov8")
OUT = r"E:/study/OpenCV_lab/bigwork/data/fog_vehicle"

NAMES1 = ['bus', 'car', 'motorcycle', 'truck']
NAMES2 = ['Animal', 'Bicycle', 'Boat', 'Bus', 'CNG', 'Car', 'Fog', 'Fresh', 'Motorbike', 'Night',
          'Pedestrian', 'Person', 'Rain', 'Road light', 'RoadLight', 'Scooter', 'Traffic Light',
          'Traffic Sign', 'Train', 'Truck', 'objects', 'sand', 'snow']

UNIFIED = ['car', 'bus', 'truck', 'motorcycle']
MAP1 = {'bus': 'bus', 'car': 'car', 'motorcycle': 'motorcycle', 'truck': 'truck'}
MAP2 = {'Bus': 'bus', 'Car': 'car', 'Truck': 'truck', 'Motorbike': 'motorcycle'}

FOG_VIDEO = re.compile(r'^(GO|GP)\w*P?0?\d{3,}')
FOG_KEEP_FAMILY = ('foggy', 'haze', 'mist')

SEED = 42
random.seed(SEED)


def read_boxes(lp):
    out = []
    if not os.path.exists(lp):
        return out
    for line in open(lp, encoding='utf-8'):
        p = line.split()
        if len(p) >= 5:
            out.append((int(float(p[0])), float(p[1]), float(p[2]), float(p[3]), float(p[4])))
    return out


def dhash(path, size=8):
    """差值哈希：返回 64bit 整数。用于近似去重。"""
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        im = Image.open(path).convert('L').resize((size + 1, size), Image.LANCZOS)
        px = list(im.getdata())
        bits = 0
        for r in range(size):
            for c in range(size):
                bits = (bits << 1) | (1 if px[r * (size + 1) + c] > px[r * (size + 1) + c + 1] else 0)
        return bits
    except Exception:
        return None


def hamming(a, b):
    return bin(a ^ b).count('1')


# ---------------------------------------------------------------- 收集候选
items = []          # dict(path, label_path, boxes, src, group)

# --- 1) foggy.v1i ---
d1_img = os.path.join(D1, "test", "images")
d1_lbl = os.path.join(D1, "test", "labels")
dropped_weather = collections.Counter()
for fn in sorted(os.listdir(d1_img)):
    stem = os.path.splitext(fn)[0]
    base = stem.split('.rf.')[0]
    m = re.match(r'^((?:GO|GP)\w*?)_frame_\d+', base)
    if m:
        fam, group = 'video', m.group(1)
    else:
        fam = re.sub(r'[-_]?\d+$', '', base).rstrip('_')
        if fam.startswith('sand_storm') or fam.startswith('snow_storm') \
           or fam.startswith('rain_storm') or fam.startswith('dusttornado'):
            dropped_weather[fam] += 1
            continue
        if not any(fam.startswith(k) for k in FOG_KEEP_FAMILY) and fam != 'd':
            dropped_weather['other:' + fam] += 1
            continue
        group = 'batch_' + fam
    bx = read_boxes(os.path.join(d1_lbl, stem + ".txt"))
    new = [(UNIFIED.index(MAP1[NAMES1[c]]), a, b, w, h) for c, a, b, w, h in bx if NAMES1[c] in MAP1]
    if not new:
        continue
    items.append(dict(src=d1_img, img=fn, boxes=new, origin='foggy.v1i', group=group))

# --- 2) Object Detect（仅含 Fog 整图标签的图）---
for split in ["train", "valid", "test"]:
    di = os.path.join(D2, split, "images")
    dl = os.path.join(D2, split, "labels")
    for fn in sorted(os.listdir(di)):
        stem = os.path.splitext(fn)[0]
        bx = read_boxes(os.path.join(dl, stem + ".txt"))
        if not any(c == 6 for c, *_ in bx):
            continue
        new = [(UNIFIED.index(MAP2[NAMES2[c]]), a, b, w, h) for c, a, b, w, h in bx if NAMES2[c] in MAP2]
        if not new:
            continue
        base = stem.split('.rf.')[0]
        g = re.sub(r'[-_]?\d+$', '', base) or base
        items.append(dict(src=di, img=fn, boxes=new, origin='object-detect', group='od_' + g))

print(f"候选图片: {len(items)}")
print(f"  来源: {collections.Counter(i['origin'] for i in items)}")
print(f"  foggy.v1i 剔除的天气族: {dict(dropped_weather)}")

# ---------------------------------------------------------------- 精确去重
seen = {}
exact_dup = 0
uniq = []
for it in items:
    p = os.path.join(it['src'], it['img'])
    h = hashlib.md5(open(p, 'rb').read()).hexdigest()
    if h in seen:
        exact_dup += 1
        continue
    seen[h] = p
    it['md5'] = h
    uniq.append(it)
print(f"精确去重移除: {exact_dup}  剩余: {len(uniq)}")

# ---------------------------------------------------------------- 近似去重
# 同组内才比较（跨组的近似不影响划分，因为组本身不跨集）
hashes = {}
near_dup = 0
kept = []
for it in uniq:
    p = os.path.join(it['src'], it['img'])
    dh = dhash(p)
    it['dhash'] = dh
    if dh is None:
        kept.append(it)
        continue
    dup = False
    for k in hashes.get(it['group'], []):
        if hamming(dh, k) <= 4:
            dup = True
            break
    if dup:
        near_dup += 1
        continue
    hashes.setdefault(it['group'], []).append(dh)
    kept.append(it)
print(f"近似去重移除: {near_dup}  剩余: {len(kept)}")

# ---------------------------------------------------------------- 划分
groups = collections.defaultdict(list)
for it in kept:
    groups[it['group']].append(it)

video_groups = {g: v for g, v in groups.items() if g.startswith(('GOPR', 'GP0', 'GP1', 'GP2'))}
other_groups = {g: v for g, v in groups.items() if g not in video_groups}

# 视频整段划分：按规模排序，最小的两个分别给 val / test
vg = sorted(video_groups.items(), key=lambda kv: -len(kv[1]))
val_vid = vg[-2][0] if len(vg) >= 3 else None
test_vid = vg[-1][0] if len(vg) >= 2 else None

split_of = {}
for g, v in video_groups.items():
    split_of[g] = 'val' if g == val_vid else ('test' if g == test_vid else 'train')

# 其余组：组级随机 8:1:1（组内含近似重复图，必须整组划分）
og = list(other_groups.items())
random.shuffle(og)
n_other = sum(len(v) for _, v in og)
tgt_val = n_other * 0.1
tgt_test = n_other * 0.1
acc_val = acc_test = 0
for g, v in og:
    if acc_test < tgt_test and len(v) <= tgt_test - acc_test + len(v) * 0.5:
        split_of[g] = 'test'; acc_test += len(v)
    elif acc_val < tgt_val:
        split_of[g] = 'val'; acc_val += len(v)
    else:
        split_of[g] = 'train'
for g, _ in og:
    split_of.setdefault(g, 'train')

# ---------------------------------------------------------------- 落盘
if os.path.exists(OUT):
    shutil.rmtree(OUT)
for s in ['train', 'val', 'test']:
    os.makedirs(os.path.join(OUT, 'images', s))
    os.makedirs(os.path.join(OUT, 'labels', s))

stat = collections.Counter()
cls_stat = collections.defaultdict(collections.Counter)
for it in kept:
    s = split_of[it['group']]
    stem = os.path.splitext(it['img'])[0]
    shutil.copy2(os.path.join(it['src'], it['img']), os.path.join(OUT, 'images', s, it['img']))
    with open(os.path.join(OUT, 'labels', s, stem + '.txt'), 'w', encoding='utf-8') as f:
        for c, a, b, w, h in it['boxes']:
            f.write(f"{c} {a:.6f} {b:.6f} {w:.6f} {h:.6f}\n")
            cls_stat[s][UNIFIED[c]] += 1
    stat[s] += 1

yaml = f"""# 雾天车辆检测数据集 (由 build_dataset.py 自动生成)
path: {OUT}
train: images/train
val: images/val
test: images/test
nc: 4
names: {UNIFIED}
"""
open(os.path.join(OUT, 'data.yaml'), 'w', encoding='utf-8').write(yaml)

print("\n=== 划分结果 ===")
for s in ['train', 'val', 'test']:
    print(f"{s:6s} images={stat[s]:5d}  boxes={sum(cls_stat[s].values()):6d}  {dict(cls_stat[s])}")
print(f"视频分组: {list(video_groups)} -> val={val_vid}, test={test_vid}")

meta = dict(total=sum(stat.values()), splits={k: v for k, v in stat.items()},
            classes=UNIFIED,
            class_boxes={k: dict(v) for k, v in cls_stat.items()},
            dropped_weather=dict(dropped_weather), exact_dup=exact_dup, near_dup=near_dup,
            candidates=len(items), val_video=val_vid, test_video=test_vid,
            video_groups=list(video_groups))
json.dump(meta, open(r"E:/study/OpenCV_lab/bigwork/data/dataset_meta.json", 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print("\n数据集已生成:", OUT)
