# -*- coding: utf-8 -*-
"""把精简版论文内容填入学校官方模板，产出 模板版 docx。
运行: E:/study/OpenCV_lab/.venv/Scripts/python.exe scripts/fill_template.py
"""
import os, json, shutil, copy
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"E:/study/OpenCV_lab/bigwork"
FIG = os.path.join(ROOT, "figures")
TPL = r"E:/study/OpenCV_lab/5 苏州科技大学毕业设计（论文）.docx"
OUT = os.path.join(ROOT, "reports", "数字图像处理大作业论文-模板版.docx")

meta = json.load(open(os.path.join(ROOT, "data", "dataset_meta.json"), encoding="utf-8"))
ev = json.load(open(os.path.join(ROOT, "data", "eval_results.json"), encoding="utf-8"))
pipe = json.load(open(os.path.join(ROOT, "data", "pipeline_results.json"), encoding="utf-8"))
n_train, n_val, n_test = meta["splits"]["train"], meta["splits"]["val"], meta["splits"]["test"]
n_total = meta["total"]
_cb = meta["class_boxes"]
n_box = sum(sum(v.values()) for v in _cb.values())
pct_small = 65.4

def fmt(x, n=3):
    return f"{x:.{n}f}"

def train_info(name):
    p = os.path.join(ROOT, "runs", name, "results.csv")
    rows = list(__import__("csv").reader(open(p, encoding="utf-8")))
    last = rows[-1]
    return int(last[0]), float(last[1]) / 60

# ---------------------------------------------------------------- 复制模板
shutil.copy(TPL, OUT)
doc = Document(OUT)
ps = doc.paragraphs
els = [p._element for p in ps]

# 锚点与原型（删除前抓取）
H1P, H2P, H3P, BODYP = (copy.deepcopy(els[i]) for i in (118, 119, 139, 120))
concl_el, thanks_el, ref_el, appx_el = els[268], els[293], els[320], els[357]
toc_anchor = els[82]

def strip_num(el):
    ppr = el.find(qn("w:pPr"))
    if ppr is not None:
        npr = ppr.find(qn("w:numPr"))
        if npr is not None:
            ppr.remove(npr)

def set_head_text(el, text):
    """清掉多余 run，首 run 写标题文本"""
    strip_num(el)
    runs = el.findall(qn("w:r"))
    first = runs[0]
    for r in runs[1:]:
        el.remove(r)
    ts = first.findall(qn("w:t"))
    for t in ts[1:]:
        first.remove(t)
    ts[0].text = text
    ts[0].set(qn("xml:space"), "preserve")

def add_el(el, anchor):
    anchor.addprevious(el)

def heading(level, text):
    proto = {1: H1P, 2: H2P, 3: H3P}[level]
    el = copy.deepcopy(proto)
    set_head_text(el, text)
    return el

def body_el(text, size=12, align=None, bold=False):
    el = copy.deepcopy(BODYP)
    p = Paragraph(el, doc._body)
    # 缩进与行距按模板默认；字号/对齐可覆盖
    runs = el.findall(qn("w:r"))
    first = runs[0]
    for r in runs[1:]:
        el.remove(r)
    ts = first.findall(qn("w:t"))
    for t in ts[1:]:
        first.remove(t)
    if not ts:
        t = OxmlElement("w:t"); first.append(t)
    else:
        t = ts[0]
    t.text = text
    t.set(qn("xml:space"), "preserve")
    rpr = first.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr"); first.insert(0, rpr)
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
    rf.set(qn("w:ascii"), "Times New Roman"); rf.set(qn("w:hAnsi"), "Times New Roman")
    rf.set(qn("w:eastAsia"), "宋体")
    for tag, val in (("w:sz", str(size * 2)), ("w:szCs", str(size * 2))):
        e = rpr.find(qn(tag))
        if e is None:
            e = OxmlElement(tag); rpr.append(e)
        e.set(qn("w:val"), val)
    if bold:
        if rpr.find(qn("w:b")) is None:
            rpr.append(OxmlElement("w:b"))
    if align is not None:
        ppr = el.find(qn("w:pPr"))
        if ppr is None:
            ppr = OxmlElement("w:pPr"); el.insert(0, ppr)
        jc = ppr.find(qn("w:jc"))
        if jc is None:
            jc = OxmlElement("w:jc"); ppr.append(jc)
        jc.set(qn("w:val"), {WD_ALIGN_PARAGRAPH.CENTER: "center"}.get(align, "left"))
    return el

def caption_el(text):
    return body_el(text, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)

def figure_el(fname, width_cm, cap):
    if not os.path.exists(os.path.join(FIG, fname)):
        print("缺图:", fname)
        return [body_el(f"（缺图 {fname}）", size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)]
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    r.add_picture(os.path.join(FIG, fname), width=Cm(width_cm))
    return [p._element, caption_el(cap)]

def table_el(headers, rows, cap):
    out = [caption_el("表" + cap)]
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = 1  # center
    tbl = t._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "000000")
        borders.append(e)
    tblPr.append(borders)
    for j, h in enumerate(headers):
        c = t.cell(0, j)
        cp = c.paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_r = cp.add_run(str(h))
        set_r.font.size = Pt(10.5); set_r.font.bold = True
        set_r.font.name = "Times New Roman"
        set_r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i + 1, j)
            cp = c.paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rr = cp.add_run(str(v))
            rr.font.size = Pt(10.5)
            rr.font.name = "Times New Roman"
            rr._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    out.append(tbl)
    out.append(body_el("", size=6))
    return out

def remove_els(a, b, els_list):
    """删除 [a,b] 区间内不含分节符的段落元素"""
    n = 0
    for el in els_list[a:b + 1]:
        ppr = el.find(qn("w:pPr"))
        if ppr is not None and ppr.find(qn("w:sectPr")) is not None:
            print("跳过含分节符段落")
            continue
        el.getparent().remove(el)
        n += 1
    return n

# ---------------------------------------------------------------- 1. 删除正文占位 [118..266]
print("删除正文占位:", remove_els(118, 266, els), "段")
# ---------------------------------------------------------------- 2. 删除目录条目 [44..81]
print("删除目录条目:", remove_els(44, 81, els), "段")

# ---------------------------------------------------------------- 3. 构建目录域
fld_p = OxmlElement("w:p")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
def _run(inner_builder):
    r = OxmlElement("w:r"); inner_builder(r); return r
r1 = _run(lambda r: r.append(OxmlElement("w:fldChar")) or None)
r1[0].set(qn("w:fldCharType"), "begin"); r1[0].set(qn("w:dirty"), "true")
r2 = OxmlElement("w:r")
it = OxmlElement("w:instrText"); it.text = ' TOC \\o "1-3" \\h \\z \\u '; it.set(qn("xml:space"), "preserve")
r2.append(it)
r3 = _run(lambda r: r.append(OxmlElement("w:fldChar")) or None)
r3[0].set(qn("w:fldCharType"), "separate")
r4 = OxmlElement("w:r")
rpr = OxmlElement("w:rPr")
rf = OxmlElement("w:rFonts")
rf.set(qn("w:ascii"), "Times New Roman"); rf.set(qn("w:hAnsi"), "Times New Roman"); rf.set(qn("w:eastAsia"), "宋体")
rpr.append(rf)
sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "24"); rpr.append(sz)
tt = OxmlElement("w:t"); tt.text = "（在 Word 中右键此处 → “更新域”即可生成目录）"
r4.append(rpr); r4.append(tt)
r5 = _run(lambda r: r.append(OxmlElement("w:fldChar")) or None)
r5[0].set(qn("w:fldCharType"), "end")
for r in (r1, r2, r3, r4, r5):
    fld_p.append(r)
toc_anchor.addprevious(fld_p)

# ---------------------------------------------------------------- 4. 正文内容（插在“结论”标题之前）
v8n, v8s = ev["yolov8n"], ev["yolov8s"]
ep_n, t_n = train_info("yolov8n_fog")
ep_s, t_s = train_info("yolov8s_fog")
spd = v8n.get("speed", {}).get("inference", None)
spd_txt = f"，单帧推理仅约 {spd:.1f} 毫秒" if spd else ""

CONTENT = [
    (1, "第1章　绪论"),
    (2, "1.1　引言"),
    (0, "随着智能交通与辅助驾驶技术的发展，车载视觉感知已成为自动驾驶技术栈的重要一环。然而在雾、霾等低能见度天气中，"
        "大气颗粒物对光线的强散射作用使道路图像出现对比度下降、色彩偏移与边缘模糊等退化，远距离车辆往往只剩模糊剪影，"
        "检测器极易漏检误检。雾天车辆检测的难点可归纳为三方面：一是成像退化随场景深度呈指数增强；二是车载视角下车辆目标"
        f"普遍偏小，本文所用数据集中约 {pct_small}% 的标注框短边不足 32 像素；三是公开雾天标注数据稀缺且多源异构，"
        "直接混用会引入系统性标注噪声。"),
    (2, "1.2　研究内容与组织结构"),
    (0, "针对上述问题，本文按“图像预处理”与“目标检测模型”两大部分组织研究。前一部分（第2、3章）聚焦数字图像处理："
        "从大气散射模型出发理解雾天退化机理，实现 CLAHE 增强与暗通道先验去雾两种经典算法，并完成多源雾天数据集的治理与构建；"
        "后一部分（第4、5章）聚焦基于 YOLOv8 的检测实验：训练不同规模的模型，并将前一部分的预处理算法以推理端串联与"
        "训练端融合两种方式与检测器结合，系统对比其收益差异。两部分以“预处理如何服务于检测”为主线衔接，"
        "实验表明预处理的价值必须与训练管线同源兑现。"),
    (1, "第2章　雾天图像预处理"),
    (2, "2.1　雾天图像退化机理与预处理算法"),
    (3, "2.1.1　大气散射模型"),
    (0, "雾天成像最常用的描述是大气散射模型。Narasimhan 与 Nayar[6] 将雾天图像 I(x) 表示为场景辐射衰减项与大气光叠加项之和："),
    ("F", "I(x) = J(x)·t(x) + A·(1 − t(x))，其中 t(x) = e^(−βd(x))"),
    (0, "式中 J(x) 为无雾场景辐射，A 为大气光，t(x) 为透射率，β 为散射系数，d(x) 为场景深度。透射率随深度指数衰减，"
        "意味着越远的目标被衰减和淹没得越严重，同一幅图像中近处车辆清晰、远处车辆模糊，目标特征呈现显著的尺度与退化"
        "双梯度分布。预处理算法的目标即从 I(x) 估计并剥离 A 与 t(x) 的影响，或在不依赖物理估计的前提下提升图像的"
        "对比度与可分性，本文分别沿这两条路线实现暗通道先验去雾与 CLAHE 增强。"),
    (3, "2.1.2　CLAHE 自适应直方图均衡"),
    (0, "全局直方图均衡对整幅图像使用同一映射曲线，在雾天图像中容易过度放大天空等大面积区域的对比度并淹没局部细节。"
        "CLAHE（限制对比度自适应直方图均衡）将图像划分为 8×8 子块，对各子块独立统计直方图，并将超出裁剪限幅"
        "（clipLimit=2.0）的直方图质量重新均匀分配，从而在增强局部对比度的同时抑制噪声放大。考虑到色彩通道间的相关性，"
        "本文将图像转换至 LAB 色彩空间，仅对亮度通道 L 执行 CLAHE，避免色度失真。该算法无物理参数依赖，单图耗时仅约 5 毫秒。"),
    (3, "2.1.3　暗通道先验去雾"),
    (0, "He 等[7]通过对数千幅户外无雾图像的统计发现：无雾图像局部区域内至少存在一个颜色通道取值极低，该最小值构成暗通道。"
        "对大气散射模型两侧取暗通道并近似无雾块暗通道为零，可得透射率粗估计 t(x) = 1 − ω·min(I/A)，其中 ω=0.95 为保留"
        "少量雾感以维持深度知觉的去雾强度系数；大气光 A 取暗通道最亮的前 0.1% 像素在原图中的均值。粗透射率存在块效应，"
        "本文以 40 像素半径的导向滤波细化边缘，恢复时透射率下限取 0.1 以抑制噪声放大："
        "J(x) = (I(x) − A)/max(t(x), 0.1) + A。全数据集统计的平均透射率介于 0.42~0.46，证实雾浓度普遍较高；"
        "去雾单图耗时约 185 毫秒，且在天空区域存在固有伪影（暗通道假设在天空不成立）。"),
    (2, "2.2　预处理算法特性对比"),
    (0, "两种预处理算法分别代表非物理增强与物理反演两条技术路线，其特性对比见表 2-1。CLAHE 胜在速度与稳定性，"
        "适合作为训练管线的默认增强手段；暗通道先验去雾胜在物理可解释与远处目标轮廓恢复，适合作为离线增强变体参与对比实验。"),
    ("T", ["对比项", "CLAHE 对比度增强", "暗通道先验去雾"],
         [["技术路线", "非物理：局部对比度增强", "物理：估计透射率反演去雾"],
          ["关键参数", "clipLimit=2.0，8×8 子块", "ω=0.95，导向滤波 r=40，t₀=0.1"],
          ["单图耗时", "约 5 ms", "约 185 ms"],
          ["主要优点", "快速、观感自然、无色度失真", "可恢复远处目标轮廓、物理可解释"],
          ["主要局限", "不突破雾造成的对比度上限", "天空伪影、耗时约为前者 37 倍"]],
         "2-1　两种预处理算法特性对比"),
    (1, "第3章　雾天车辆数据集治理与预处理效果"),
    (2, "3.1　原始数据集体检"),
    (0, "预处理与检测都需要高质量的雾天数据，而公开数据集并不直接可用。本文选用两个 Roboflow Universe 数据集："
        "foggy 数据集共 1873 幅、标注四类车辆，名为 foggy 实为混合天气集——891 幅行车记录仪视频帧为真实雾天"
        "（抽样目视确认），其余 982 幅按文件名分为 foggy、haze、mist、sand_storm、snow_storm、rain_storm 等，"
        "非雾样本占 52.4%；Object Detect 数据集共 6000 幅、23 类，存在类别冗余（Road light 与 RoadLight 并存、"
        "objects 仅 1 次），且 Fog、Night、Rain、snow、sand、Fresh 六个类别的标注框面积中位数均为 640×640，"
        "即整幅图像大小，本质是被“画”成目标框的图像级场景标签，若参与训练将严重干扰真实目标的学习。"),
    (2, "3.2　清洗、合并与防泄漏划分"),
    (0, "数据治理按四步进行：第一步筛选雾天样本，foggy 数据集保留 12 段视频帧及 foggy、haze、mist 开头的 278 幅，"
        "剔除沙尘、雨、雪、尘卷风共 704 幅；Object Detect 数据集以 Fog 场景标签为筛选条件保留 944 幅。"
        "第二步剔除伪框并统一类别，考虑 foggy 数据集仅标注车辆，保留行人等类别将在 1169 幅图上形成系统性漏标，"
        "故取两数据集标注交集，统一为轿车、客车、货车、摩托车四类。第三步去重，MD5 精确去重移除 0 幅，"
        "dHash 感知哈希（同组内汉明距离≤4）移除 13 幅近似重复帧。第四步防泄漏划分，12 段视频整段划分"
        "（10 段入训练集，GOPR0479 入验证集，GOPR0480 入测试集），确保测试场景与训练场景完全不同；"
        "其余图像按文件名前缀分组后以组为单位按 8:1:1 随机划分。"),
    (2, "3.3　预处理效果与数据统计"),
    (0, f"最终数据集共 {n_total} 幅图像、{n_box} 个标注框（训练 {n_train}、验证 {n_val}、测试 {n_test}），划分统计见表 3-1。"
        "图 3-1 显示训练集类别严重不均衡：轿车 7368 个实例占 85.4%，摩托车仅 63 个，相差超过 100 倍；"
        f"图 3-2 显示 {pct_small}% 的框短边小于 32 像素，小目标占绝对多数。图 3-3 给出同一浓雾路段在两种预处理算法下的"
        "视觉效果：CLAHE 在保持自然观感的前提下恢复了车辆与背景的对比度；去雾后的图像整体偏暗、饱和度显著提升，"
        "远处车辆的轮廓得到一定恢复，但天空出现明显的色块伪影，与 2.1.3 节的理论分析一致。"
        "预处理后的图像将作为第二部分检测实验的输入变体。"),
    ("T", ["划分", "图像数", "标注框数", "轿车", "客车", "货车", "摩托车"],
         [["训练集", n_train, sum(_cb["train"].values()), _cb["train"]["car"], _cb["train"]["bus"],
           _cb["train"]["truck"], _cb["train"]["motorcycle"]],
          ["验证集", n_val, sum(_cb["val"].values()), _cb["val"]["car"], _cb["val"]["bus"],
           _cb["val"]["truck"], _cb["val"]["motorcycle"]],
          ["测试集", n_test, sum(_cb["test"].values()), _cb["test"]["car"], _cb["test"]["bus"],
           _cb["test"]["truck"], _cb["test"]["motorcycle"]],
          ["合计", n_total, n_box, _cb["train"]["car"] + _cb["val"]["car"] + _cb["test"]["car"],
           _cb["train"]["bus"] + _cb["val"]["bus"] + _cb["test"]["bus"],
           _cb["train"]["truck"] + _cb["val"]["truck"] + _cb["test"]["truck"],
           _cb["train"]["motorcycle"] + _cb["val"]["motorcycle"] + _cb["test"]["motorcycle"]]],
         "3-1　治理后雾天车辆数据集统计"),
    ("G", "fig_dataset_stat.png", 14.2, "图 3-1　数据集类别分布与划分比例"),
    ("G", "fig_box_size.png", 10.5, "图 3-2　训练集标注框尺寸分布（对数坐标）"),
    ("G", "fig_preprocess_effect.png", 14.5, "图 3-3　同一浓雾图像的预处理效果对比（原图 / CLAHE / 暗通道去雾）"),
    (1, "第4章　基于YOLOv8的车辆检测模型与实验设置"),
    (2, "4.1　YOLOv8 网络结构"),
    (0, "现代单阶段检测器由骨干网络、颈部网络与检测头组成。骨干网络以 ResNet[3] 的残差结构为基础提取多层次特征；"
        "FPN[4] 通过自顶向下侧向连接融合多尺度特征，是小目标检测的关键；Focal Loss[5] 缓解了正负样本不均衡问题。"
        "YOLOv8[2] 在此基础上做了多项改进：骨干网络以 C2f 模块取代 C3，引入更密集的跨层分支连接，保留更丰富的"
        "小目标梯度流；颈部采用 PAN-FPN 双向融合，输出 P3/P4/P5 三个尺度特征，其中下采样 8 倍的 P3 尺度专门负责"
        "小目标；检测头采用解耦设计并取消锚框，以分布焦点损失（DFL）建模边界框位置分布，分类分支采用二元交叉熵、"
        "回归分支由 CIoU 与 DFL 损失组成，训练时由 TaskAlignedAssigner 依据分类得分与 IoU 的加权组合动态分配正样本。"
        "YOLOv8 提供 n/s/m/l/x 五种规模，本文选用差异最大的 n 与 s 两档进行容量对比实验。"),
    (2, "4.2　实验环境与训练策略"),
    (0, "实验硬件为 NVIDIA GeForce RTX 4070 Laptop GPU（8 GB 显存），软件环境为 Windows 11、Python 3.13、"
        "PyTorch 2.6.0（CUDA 12.4）与 Ultralytics 8.4.204，全程启用混合精度。两种规模模型均加载 COCO 预训练权重"
        "迁移学习，输入分辨率 640×640，训练 100 个 epoch 并配合早停（patience=30），batch size 32，随机种子 42 保证"
        "可复现，优化器由框架自适应选择、学习率余弦退火。数据增强采用默认组合：Mosaic 四图拼接增加小目标场景多样性，"
        "HSV 色彩抖动模拟不同雾浓度，水平翻转保持语义；最后 10 个 epoch 关闭 Mosaic 以在真实分布上收敛。"
        "评价指标以 mAP@0.5 与 mAP@0.5:0.95 为主。"),
    (1, "第5章　实验结果与分析"),
    (2, "5.1　预处理与检测器的融合方式对比"),
    (0, "本节是两部分工作的交汇点：将第2章的两种预处理算法分别以推理端串联（原图模型不变，检测前逐图处理）与"
        "训练端融合（训练集整体预处理后重训同规模模型，测试同源）两种方式与 YOLOv8n 结合，五种配置除预处理外设置"
        "完全一致。表 5-1 表明，预处理的价值取决于接入位置：训练端融合时 CLAHE 与去雾分别将 mAP@0.5 提升至 "
        f"{fmt(pipe['clahe_train']['map50'])} 与 {fmt(pipe['dcp_train']['map50'])}（基线 {fmt(ev['yolov8n']['map50'])}，"
        "提升约 5.9 个百分点，mAP@0.5:0.95 相对提升约 15%）——预处理压缩了雾浓度差异带来的动态范围，等效于面向任务的"
        f"归一化；推理端串联则精度不升反降，去雾时 mAP@0.5 仅 {fmt(pipe['dcp']['map50'])}，原因是预处理后的图像偏离了"
        "检测器的训练分布。图 5-2 的定性对比中，同一密集车流场景原图与 CLAHE 流水线分别检出 50 与 51 个目标，"
        "去雾后仅 41 个。两种算法训练端提升几乎一致，而 CLAHE 耗时仅为去雾的 1/37，工程上推荐 CLAHE 作为训练端"
        "预处理方案。"),
    ("T", ["配置", "P", "R", "mAP@0.5", "mAP@0.5:0.95", "预处理(ms/图)"],
         [["原图（基线）", fmt(ev["yolov8n"]["precision"]), fmt(ev["yolov8n"]["recall"]),
           fmt(ev["yolov8n"]["map50"]), fmt(ev["yolov8n"]["map"]), "0"],
          ["推理端 CLAHE", fmt(pipe["clahe"]["P"]), fmt(pipe["clahe"]["R"]),
           fmt(pipe["clahe"]["map50"]), fmt(pipe["clahe"]["map"]), "5"],
          ["推理端 DCP", fmt(pipe["dcp"]["P"]), fmt(pipe["dcp"]["R"]),
           fmt(pipe["dcp"]["map50"]), fmt(pipe["dcp"]["map"]), "185"],
          ["训练端 CLAHE", fmt(pipe["clahe_train"]["P"]), fmt(pipe["clahe_train"]["R"]),
           fmt(pipe["clahe_train"]["map50"]), fmt(pipe["clahe_train"]["map"]), "5"],
          ["训练端 DCP", fmt(pipe["dcp_train"]["P"]), fmt(pipe["dcp_train"]["R"]),
           fmt(pipe["dcp_train"]["map50"]), fmt(pipe["dcp_train"]["map"]), "185"]],
         "5-1　预处理与检测器两种融合方式的性能对比"),
    ("G", "fig_preprocess_all.png", 14.2, "图 5-1　五种配置的检测性能综合对比"),
    ("G", "fig_pipeline_vis.png", 14.5, "图 5-2　同一路段图像在三种推理端串联流水线下的检测结果"),
    (2, "5.2　训练过程与模型规模对比"),
    (0, "模型规模方面，YOLOv8n 以 mAP@0.5=" + fmt(v8n["map50"]) + "、mAP@0.5:0.95=" + fmt(v8n["map"]) +
        " 全面略优于参数量三倍多的 YOLOv8s（mAP@0.5=" + fmt(v8s["map50"]) + "），其验证集 mAP 同样更高"
        "（0.634 对 0.602）。这一反直觉结果源于数据规模与模型容量的失配：训练集仅 1700 余幅且多来自十段视频，"
        "容量更大的模型更容易记住训练场景的特异性纹理而非学习泛化特征，在少数类别上退化尤为明显——客车 mAP@0.5 从 "
        f"{fmt(v8n['per_class']['bus']['map50'])} 降至 {fmt(v8s['per_class']['bus']['map50'])}。"
        f"工程含义明确：中小规模自建数据集应优先投入数据质量而非模型容量{spd_txt}。受早停控制，"
        f"两模型实际训练 {ep_n} / {ep_s} 个 epoch（约 {t_n:.0f} / {t_s:.0f} 分钟）。"),
    ("G", "fig_train_curves_v8n.png", 14.5, "图 5-3　YOLOv8n 训练过程曲线"),
    ("G", "fig_class_compare.png", 12.5, "图 5-4　各类别 mAP@0.5 对比"),
    (2, "5.3　检测效果可视化与改进方向"),
    (0, "图 5-5 展示基线模型的典型检测结果：中近距车辆可稳定检出且定位准确，被部分遮挡的车辆仍可检出；浓雾中远距离"
        "车辆仅剩模糊轮廓，出现明显漏检，精确率整体高于召回率也印证漏检是主要错误模式。综合两部分工作，改进方向包括："
        f"针对占比 {pct_small}% 的小目标提升输入分辨率或引入 P2 检测尺度；对客车、摩托车过采样或加权；"
        "将训练端离线预处理升级为可学习的轻量去雾前端，与检测器端到端联合训练；扩充多场景测试集以获得更稳健的性能估计。"),
    ("G", "fig_detect_vis.png", 14.5, "图 5-5　YOLOv8n 测试集检测效果示例"),
]

for item in CONTENT:
    kind = item[0]
    if kind in (1, 2, 3):
        add_el(heading(kind, item[1]), concl_el)
    elif kind == 0:
        add_el(body_el(item[1]), concl_el)
    elif kind == "F":
        add_el(body_el(item[1], align=WD_ALIGN_PARAGRAPH.CENTER), concl_el)
    elif kind == "G":
        for el in figure_el(item[1], item[2], item[3]):
            add_el(el, concl_el)
    elif kind == "T":
        headers, rows, cap = item[1], item[2], item[3]
        for el in table_el(headers, rows, cap):
            add_el(el, concl_el)

# ---------------------------------------------------------------- 5. 结论/致谢正文
def fill_placeholder(anchor_heading_el, text):
    """替换紧随标题之后的第一个非空占位段文本"""
    cur = anchor_heading_el.getnext()
    while cur is not None:
        if cur.tag == qn("w:p"):
            texts = "".join(t.text or "" for t in cur.findall(".//" + qn("w:t")))
            if texts.strip():
                runs = cur.findall(qn("w:r"))
                first = runs[0]
                for r in runs[1:]:
                    cur.remove(r)
                ts = first.findall(qn("w:t"))
                for t in ts[1:]:
                    first.remove(t)
                if ts:
                    ts[0].text = text
                else:
                    tt = OxmlElement("w:t"); tt.text = text; first.append(tt)
                ts0 = first.findall(qn("w:t"))[0]
                ts0.set(qn("xml:space"), "preserve")
                return True
        cur = cur.getnext()
    return False

concl_txt = ("本文按“图像预处理”与“目标检测模型”两大部分完成了雾天车辆检测的完整研究。第一部分实现了 CLAHE 与"
             "暗通道先验去雾两种经典算法，并通过数据体检发现 foggy 数据集非雾样本占 52.4%、Object Detect 数据集存在"
             "六个整图级伪目标类别等问题，提出了“语义筛选+伪框剔除+类别统一+双重去重+按视频源分组划分”的数据治理范式。"
             "第二部分在统一数据集上的实验给出三个结论：其一，轻量的 YOLOv8n（mAP@0.5=" + fmt(v8n["map50"]) +
             "）优于 YOLOv8s，小数据集下模型容量并非越大越好；其二，预处理融入训练管线使 mAP@0.5 提升至 " +
             fmt(pipe["clahe_train"]["map50"]) + "（CLAHE）与 " + fmt(pipe["dcp_train"]["map50"]) +
             "（去雾），仅在推理端串联反而降分，“先增强再检测”的收益必须与训练管线同源兑现；其三，占比 " +
             str(pct_small) + "% 的小目标与类别不均衡仍是核心瓶颈。本文的不足在于测试集规模较小、去雾依赖固定参数，"
             "后续将探索可学习去雾前端与检测器的端到端联合优化。")
print("结论填充:", fill_placeholder(concl_el, concl_txt))
thanks_txt = ("感谢《数字图像处理》课程构建了从成像机理、经典图像处理到深度学习目标检测的完整知识链条，"
              "本文第一部分的预处理算法与第二部分的检测实验正是这两条脉络的结合。感谢任课教师郝永静老师在大作业"
              "选题与规范写作方面的指导，也感谢 Roboflow Universe 社区贡献者提供的公开数据集。由于笔者水平有限，"
              "文中难免存在疏漏，恳请老师批评指正。")
print("致谢填充:", fill_placeholder(thanks_el, thanks_txt))

# ---------------------------------------------------------------- 6. 参考文献
refs = [
    "Redmon J, Divvala S, Girshick R, et al. You Only Look Once: Unified, Real-Time Object Detection[C]//CVPR. Las Vegas: IEEE, 2016: 779-788.",
    "Jocher G, Chaurasia A, Qiu J. Ultralytics YOLOv8[CP/OL]. (2023-01-10). https://github.com/ultralytics/ultralytics.",
    "He K, Zhang X, Ren S, et al. Deep Residual Learning for Image Recognition[C]//CVPR. Las Vegas: IEEE, 2016: 770-778.",
    "Lin T Y, Dollár P, Girshick R, et al. Feature Pyramid Networks for Object Detection[C]//CVPR. Honolulu: IEEE, 2017: 936-944.",
    "Lin T Y, Goyal P, Girshick R, et al. Focal Loss for Dense Object Detection[C]//ICCV. Venice: IEEE, 2017: 2980-2988.",
    "Narasimhan S G, Nayar S K. Vision and the atmosphere[J]. International Journal of Computer Vision, 2002, 48(3): 233-254.",
    "He K, Sun J, Tang X. Single image haze removal using dark channel prior[J]. IEEE TPAMI, 2011, 33(12): 2341-2353.",
    "Zhu Q, Mai J, Shao L. A fast single image haze removal algorithm using color attenuation prior[J]. IEEE TIP, 2015, 24(11): 3522-3533.",
    "Li B, Ren W, Fu D, et al. Benchmarking single-image dehazing and beyond[J]. IEEE TIP, 2018, 28(1): 492-505.",
    "Girshick R, Donahue J, Darrell T, et al. Rich feature hierarchies for accurate object detection and semantic segmentation[C]//CVPR. Columbus: IEEE, 2014: 580-587.",
    "Ren S, He K, Girshick R, et al. Faster R-CNN: Towards real-time object detection with region proposal networks[J]. IEEE TPAMI, 2017, 39(6): 1137-1149.",
    "Liu W, Anguelov D, Erhan D, et al. SSD: Single shot multibox detector[C]//ECCV. Amsterdam: Springer, 2016: 21-37.",
    "刘书刚, 张林坤, 杜昊东, 等. 雾天条件下改进YOLOv4的目标检测[J]. 系统仿真学报, 2023, 35(8).",
    "谷芳, 朱凯. YOLO-FOG雾天目标检测算法[J]. 装备机械, 2024(2).",
    "郭俊, 邵梦真, 陈昕羽, 等. 基于YOLOv8改进的雾天环境下车辆检测[J]. 软件工程, 2024(12).",
]
# 删除参考文献标题与附录X之间的所有段落
cur = ref_el.getnext()
to_del = []
while cur is not None and cur is not appx_el:
    to_del.append(cur)
    cur = cur.getnext()
for el in to_del:
    el.getparent().remove(el)
print("参考文献区清理:", len(to_del), "段")
for i, r in enumerate(refs, 1):
    add_el(body_el(f"[{i}] {r}", size=10.5), appx_el)

# ---------------------------------------------------------------- 7. 封面性质勾选
for p in doc.paragraphs[:12]:
    if "毕业论文□" in p.text:
        full = "性  质：毕业设计□       毕业论文☑"
        runs = p.runs
        if runs:
            runs[0].text = full
            for r in runs[1:]:
                r.text = ""
            print("封面性质已勾选")

doc.save(OUT)
print("saved:", OUT)
