# -*- coding: utf-8 -*-
"""生成精简版论文（正文约4-5千字）：数字图像处理大作业论文-精简版.docx"""
import os, csv, json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"E:/study/OpenCV_lab/bigwork"
FIG = os.path.join(ROOT, "figures")
meta = json.load(open(os.path.join(ROOT, "data", "dataset_meta.json"), encoding="utf-8"))
ev = json.load(open(os.path.join(ROOT, "data", "eval_results.json"), encoding="utf-8"))
pipe = json.load(open(os.path.join(ROOT, "data", "pipeline_results.json"), encoding="utf-8"))

TITLE = "基于YOLOv8的雾天道路车辆目标检测方法研究"
TITLE_EN = "Research on Foggy Road Vehicle Object Detection Method Based on YOLOv8"
KEYWORDS = "雾天；目标检测；YOLOv8；卷积神经网络；小目标"
KEYWORDS_EN = "foggy weather; object detection; YOLOv8; convolutional neural network; small object"
CN = {"car": "轿车", "bus": "客车", "truck": "货车", "motorcycle": "摩托车"}

n_train, n_val, n_test = meta["splits"]["train"], meta["splits"]["val"], meta["splits"]["test"]
n_total = meta["total"]
cb = meta["class_boxes"]["train"]
n_box_train = sum(cb.values())
n_box = n_box_train + sum(meta["class_boxes"]["val"].values()) + sum(meta["class_boxes"]["test"].values())
pct_small = 65.4

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.54)
sec.left_margin = sec.right_margin = Cm(3.17)
sec.header_distance, sec.footer_distance = Cm(1.5), Cm(1.75)

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def set_font(run, cn="宋体", en="Times New Roman", size=12, bold=False, color=None):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    if color:
        run.font.color.rgb = RGBColor(*color)


def para(text="", cn="宋体", en="Times New Roman", size=12, bold=False, align=None,
         indent=True, line=1.5, before=0, after=0, color=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    if line:
        pf.line_spacing = line
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if align is not None:
        pf.alignment = align
    if indent:
        pf.first_line_indent = Pt(size * 2)
    r = p.add_run(text)
    set_font(r, cn, en, size, bold, color)
    return p


def h1(text):
    para(text, cn="黑体", size=15, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=18, after=12)


def h2(text):
    para(text, cn="黑体", size=14, indent=False, before=10, after=6)


def body(text):
    para(text, size=12)


def caption(text, before=2, after=8):
    para(text, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=before, after=after)


def figure(fname, width_cm, cap):
    if not os.path.exists(os.path.join(FIG, fname)):
        print("缺图:", fname)
        return
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    r = p.add_run()
    r.add_picture(os.path.join(FIG, fname), width=Cm(width_cm))
    caption(cap)


def add_table(headers, rows, cap=None, font_size=10.5):
    if cap:
        caption(cap, before=6, after=2)
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "000000")
        borders.append(e)
    t._tbl.tblPr.append(borders)
    for j, htxt in enumerate(headers):
        cell = t.cell(0, j)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(cell.paragraphs[0].add_run(str(htxt)), size=font_size, bold=True)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = t.cell(i + 1, j)
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_font(cell.paragraphs[0].add_run(str(v)), size=font_size)
    para("", size=6, indent=False, after=4)
    return t


def page_break():
    doc.add_page_break()


def fmt(x, n=3):
    return f"{x:.{n}f}"


def train_info(name):
    p = os.path.join(ROOT, "runs", name, "results.csv")
    rows = list(csv.reader(open(p, encoding="utf-8")))
    last = rows[-1]
    return int(last[0]), float(last[1]) / 60


# ================================================================== 封面
para("", indent=False, after=10)
para("苏州科技大学", cn="黑体", size=26, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=6)
para("毕业设计（论文）", cn="黑体", size=22, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=24)
cover = [("题　　目", TITLE), ("性　　质", "毕业设计□　　毕业论文☑"),
         ("院　　系", "电子与信息工程学院"), ("专　　业", "××××××"),
         ("年　　级", "20××级"), ("姓　　名", "×××"),
         ("学　　号", "×××××××××"), ("指导教师", "郝永静")]
t = doc.add_table(rows=len(cover), cols=2)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (k, v) in enumerate(cover):
    c0, c1 = t.cell(i, 0), t.cell(i, 1)
    c0.width, c1.width = Cm(3.6), Cm(9.5)
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(p0.add_run(k + "："), cn="黑体", size=14)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p1.add_run(v), size=14)
    ppr = p1._p.get_or_add_pPr()
    pb = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "6"); b.set(qn("w:color"), "000000")
    pb.append(b); ppr.append(pb)
para("", indent=False, after=20)
para("二〇二六年十一月", cn="黑体", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
page_break()

# ================================================================== 中文摘要
para(TITLE, cn="黑体", size=16, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=8)
para("摘　　要", cn="黑体", size=16, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=6)
abs_cn = (
    "雾天低能见度会显著降低道路图像的对比度与清晰度，使基于视觉的车辆感知变得困难。本文基于两个"
    " Roboflow 公开数据集构建了统一的雾天车辆检测数据集：通过文件名语义与场景标签筛选雾天样本，"
    "剔除以整图形式标注的伪目标框，将类别统一为轿车、客车、货车、摩托车四类，经 MD5 与 dHash 双重去重，"
    "并按视频源分组划分以避免相邻帧泄漏，最终得到 1977 幅图像、10108 个标注框。在该数据集上分别训练了"
    " YOLOv8n 与 YOLOv8s 两种规模的模型。实验结果表明，轻量的 YOLOv8n 在独立测试集上取得"
    f" mAP@0.5={fmt(ev['yolov8n']['map50'])}，优于容量更大的 YOLOv8s（mAP@0.5={fmt(ev['yolov8s']['map50'])}），"
    "说明小数据集与分布偏移条件下模型容量并非越大越好；数据集中 65.4% 的目标短边小于 32 像素，"
    "小目标与类别不均衡是召回率的主要瓶颈。本文的数据治理流程与对比实验可为恶劣天气下的目标检测研究提供参考。")
para(abs_cn, size=12)
para("", indent=False, size=6)
para("关键词　" + KEYWORDS, size=12, indent=False)
page_break()

# ================================================================== 英文摘要
para(TITLE_EN, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=8)
para("Abstract", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=6)
abs_en = (
    "Foggy weather significantly reduces the contrast and clarity of road images, making vision-based vehicle "
    "perception difficult. Based on two Roboflow public datasets, this paper constructs a unified foggy vehicle "
    "detection dataset: foggy samples are selected by filename semantics and scene tags, pseudo-object boxes "
    "annotated as full images are removed, the label space is unified into four vehicle categories, MD5 and dHash "
    "deduplication are applied, and the dataset is split by video source to avoid frame-level data leakage, "
    "resulting in 1977 images with 10108 boxes. YOLOv8n and YOLOv8s are trained and compared on this dataset. "
    f"Results show that the lightweight YOLOv8n achieves mAP@0.5 of {fmt(ev['yolov8n']['map50'])} on the independent "
    f"test set, outperforming the larger YOLOv8s ({fmt(ev['yolov8s']['map50'])}), indicating that model capacity does "
    "not always pay off under small datasets and distribution shift; small objects accounting for 65.4% of instances "
    "and class imbalance are the main recall bottlenecks. The data governance pipeline and comparative experiments "
    "can serve as a reference for object detection research under adverse weather.")
para(abs_en, size=12)
para("", indent=False, size=6)
para("Key words　" + KEYWORDS_EN, size=12, indent=False)
page_break()

# ================================================================== 目录
para("目　　录", cn="黑体", size=16, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=8)
toc_items = [
    ("第1章　绪论", 1), ("1.1　研究背景与意义", 2), ("1.2　国内外研究现状", 2),
    ("1.3　本文主要工作与组织结构", 2),
    ("第2章　雾天成像机理与YOLOv8", 1), ("2.1　雾天图像退化机理", 2),
    ("2.2　YOLOv8 网络结构", 2),
    ("第3章　雾天车辆检测数据集构建", 1), ("3.1　原始数据集分析", 2),
    ("3.2　数据清洗与合并", 2), ("3.3　数据集划分与统计分析", 2),
    ("第4章　实验设计与模型训练", 1), ("4.1　实验环境与超参数设置", 2),
    ("4.2　图像预处理流水线设计", 2),
    ("第5章　实验结果与分析", 1), ("5.1　训练过程分析", 2),
    ("5.2　模型性能对比", 2), ("5.3　各类别检测性能分析", 2),
    ("5.4　图像预处理与检测器的融合方式对比", 2),
    ("5.5　检测效果可视化与改进方向", 2),
    ("结论与展望", 1), ("参考文献", 1), ("致谢", 1),
]
for txt, lv in toc_items:
    p = para(txt, size=12, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
    if lv == 1:
        p.runs[0].font.bold = True
para("（提示：在 Word 中选中本页，用“引用 → 目录 → 自动目录”替换为带页码目录）",
     size=9, indent=False, color=(192, 0, 0))
page_break()

# ================================================================== 第1章
h1("第1章　绪论")
h2("1.1　研究背景与意义")
body("随着智能交通与辅助驾驶技术的发展，车载视觉感知已成为自动驾驶技术栈的重要一环。然而在雾、霾等低能见度"
     "天气中，大气颗粒物对光线的强散射作用使道路图像出现对比度下降、色彩偏移与边缘模糊等退化，远距离车辆往往"
     "只剩模糊剪影，检测器极易漏检误检，直接威胁行车安全。雾天车辆检测的难点可归纳为三方面：一是成像退化随"
     "场景深度呈指数增强；二是车载视角下车辆目标普遍偏小，本文所用数据集中约 " + str(pct_small) + "% 的标注框"
     "短边不足 32 像素，属典型小目标；三是公开雾天标注数据稀缺，且不同来源数据集类别体系互不兼容，"
     "直接混用会引入系统性标注噪声。因此，在治理好数据的前提下选择合适的检测模型并客观评估其性能，"
     "具有明确的工程价值。")
h2("1.2　国内外研究现状")
body("目标检测经历了从 VJ、HOG、DPM 等人工特征方法到深度学习的跨越。R-CNN[10] 将卷积神经网络引入检测后，"
     " Faster R-CNN[11] 等两阶段方法与 YOLO[1]、SSD[12] 等单阶段方法相继出现，后者将检测建模为端到端回归，"
     "实现了实时检测。Ultralytics 于 2023 年发布的 YOLOv8[2] 采用无锚框检测头与 C2f 特征融合模块，"
     "在精度与速度间取得了良好平衡。针对恶劣天气场景，刘书刚等[13]将去雾网络与 YOLOv4 结合，谷芳等[14]提出"
     "轻量化的 YOLO-FOG，郭俊等[15]提出面向雾天车辆检测的 CSM-YOLOv8。这些工作大多聚焦网络结构改进，"
     "而对数据集本身的伪标签、跨集类别冲突与视频帧泄漏等问题讨论较少，这正是本文从数据视角切入的动因。")
h2("1.3　本文主要工作与组织结构")
body("本文以“数据治理+模型对比”为主线，主要工作包括：对两个公开数据集进行完整数据体检，发现其标签噪声与"
     "天气混杂问题；设计雾天样本筛选、伪框剔除、类别统一、双重去重与按视频源分组的防泄漏划分流水线；"
     "在统一数据集上训练并对比 YOLOv8n 与 YOLOv8s；最后在独立测试集上进行定量评测、可视化与误差分析。"
     "全文共分五章，第2章介绍相关理论，第3章论述数据集构建，第4章给出实验设计，第5章分析实验结果。")
page_break()

# ================================================================== 第2章
h1("第2章　雾天成像机理与YOLOv8")
h2("2.1　雾天图像退化机理")
body("雾天成像最常用的描述是大气散射模型。Narasimhan 与 Nayar[6] 将雾天图像 I(x) 表示为场景辐射衰减项与"
     "大气光叠加项之和：")
para("I(x) = J(x)·t(x) + A·(1 − t(x))，其中 t(x) = e^(−βd(x))", size=12,
     align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
body("式中 J(x) 为无雾场景辐射，A 为大气光，t(x) 为透射率，β 为散射系数，d(x) 为场景深度。透射率随深度"
     "指数衰减，意味着越远的目标被衰减和淹没得越严重，同一幅图像中近处车辆清晰、远处车辆模糊，目标特征呈现"
     "显著的尺度与退化双梯度分布。经典去雾方法如暗通道先验[7]、颜色衰减先验[8]可显式恢复清晰图像；"
     "而深度检测器也可以通过大规模雾天数据学习自适应适应退化分布。本文选择直接在雾天数据上训练检测模型，"
     "其与“先去雾再检测”路线的优劣将在第5章结合结果讨论。")
h2("2.2　YOLOv8 网络结构")
body("现代单阶段检测器由骨干网络、颈部网络与检测头组成。骨干网络以 ResNet[3] 的残差结构为基础提取多层次"
     "特征；FPN[4] 通过自顶向下侧向连接融合多尺度特征，是小目标检测的关键；Focal Loss[5] 缓解了正负样本"
     "不均衡问题。YOLOv8[2] 在此基础上做了多项改进：骨干网络以 C2f 模块取代 C3，引入更密集的跨层分支连接，"
     "保留更丰富的小目标梯度流；颈部采用 PAN-FPN 双向融合，输出 P3/P4/P5 三个尺度特征，其中下采样 8 倍的"
     " P3 尺度专门负责小目标；检测头采用解耦设计并取消锚框，以分布焦点损失（DFL）建模边界框位置分布；"
     "训练时由 TaskAlignedAssigner 依据分类得分与 IoU 的加权组合动态分配正样本。YOLOv8 提供 n/s/m/l/x "
     "五种规模，本文选用差异最大的 n 与 s 两档进行容量对比实验。")
page_break()

# ================================================================== 第3章
h1("第3章　雾天车辆检测数据集构建")
h2("3.1　原始数据集分析")
body("本文选用两个 Roboflow Universe 公开数据集。foggy 数据集共 1873 幅图像，标注 bus、car、motorcycle、"
     " truck 四类车辆。逐幅分析文件名发现，它名为 foggy，实为混合恶劣天气集：891 幅是行车记录仪视频帧"
     "（12 段视频，抽样目视确认为雾天），其余 982 幅按命名分为 foggy（102）、haze（94）、mist（82）、"
     " sand_storm（217）、snow_storm（203）、rain_storm（195）等，非雾样本占 52.4%。"
     " Object Detect 数据集共 6000 幅、23 类，存在明显标注缺陷：其一，类别冗余，如 Road light 与 "
     " RoadLight 并存、objects 仅出现 1 次；其二，经统计验证，Fog、Night、Rain、snow、sand、Fresh 六个"
     "类别的标注框面积中位数均为 640×640，即整幅图像大小（99% 以上的框宽高超过图像的 98%），"
     "本质是图像级场景标签而非目标框，若参与训练将严重干扰真实目标的学习。")
add_table(["统计项", "foggy 数据集", "Object Detect 数据集"],
          [["图像总数", "1873", "6000"],
           ["标注框总数", "11241", "68269"],
           ["场景伪类别", "无", "6 个（Fog/Night/Rain/snow/sand/Fresh）"],
           ["非雾天气样本", "约 982 幅（52.4%）", "雨/雪/沙尘等约 2900 幅"]],
          cap="表 3-1　两个原始数据集的对比")
h2("3.2　数据清洗与合并")
body("数据清洗与合并按四步进行。第一步筛选雾天样本：foggy 数据集保留 12 段视频帧及 foggy、haze、mist 开头的"
     " 278 幅图像，剔除沙尘、雨、雪、尘卷风共 704 幅；Object Detect 数据集以 Fog 场景标签为图像级筛选条件，"
     "保留 944 幅。第二步剔除伪框并统一类别：删除全部场景伪类框，考虑到 foggy 数据集仅标注车辆，"
     "若保留行人、标志等类别将在 1169 幅图上形成系统性漏标，故取两数据集标注范围的交集，统一为轿车、客车、"
     "货车、摩托车四类。第三步去重：MD5 精确去重移除 0 幅，dHash 感知哈希（同组内汉明距离≤4）移除 13 幅"
     "近似重复帧。第四步防泄漏划分：12 段视频整段划分，10 段入训练集、GOPR0479 入验证集、GOPR0480 入测试集，"
     "确保测试场景与训练场景完全不同；其余单幅图像按文件名前缀分组后以组为单位按 8:1:1 随机划分。")
h2("3.3　数据集划分与统计分析")
body(f"最终数据集共 {n_total} 幅图像、{n_box} 个标注框，其中训练集 {n_train} 幅、验证集 {n_val} 幅、"
     f"测试集 {n_test} 幅。图 3-1 显示训练集类别严重不均衡：轿车 7368 个实例占 85.4%，摩托车仅 63 个，"
     "相差超过 100 倍。图 3-2 的框尺寸统计显示 " + str(pct_small) + "% 的框短边小于 32 像素，"
     "框宽中位数仅 23.5 像素，远距离车辆在雾气衰减与低分辨率双重作用下信息极少，构成本任务最核心的难点。"
     "图 3-3 为典型样例，可见近处车辆保有基本轮廓而远处车辆几乎融入背景。"
     "另需说明，抽样检查发现 mist 开头的部分图像实际为雪景，源数据集命名本身即有噪声。")
figure("fig_dataset_stat.png", 14.2, "图 3-1　数据集类别分布与划分比例")
figure("fig_box_size.png", 10.5, "图 3-2　训练集标注框尺寸分布（对数坐标）")
figure("fig_samples.png", 14.6, "图 3-3　数据集典型样例")
page_break()

# ================================================================== 第4章
h1("第4章　实验设计与模型训练")
h2("4.1　实验环境与超参数设置")
body("实验硬件为 NVIDIA GeForce RTX 4070 Laptop GPU（8 GB 显存），软件环境为 Windows 11、Python 3.13、"
     " PyTorch 2.6.0（CUDA 12.4）与 Ultralytics 8.4.204，训练全程启用混合精度。评价指标采用目标检测通用"
     "标准：以 IoU≥0.5 且类别正确为真正例，计算精确率 P 与召回率 R，PR 曲线下面积即 AP；mAP@0.5 为各类"
     " AP 的均值，mAP@0.5:0.95 在 IoU 阈值 0.5~0.95 十档下取均值，对定位精度要求更严格，作为主要对比指标。")
body("本文分别训练 YOLOv8n（3.1M 参数、8.6 GFLOPs）与 YOLOv8s（11.1M 参数）以对比网络容量的影响，"
     "两者均加载 COCO 预训练权重迁移学习。主要超参数见表 4-1：训练 100 个 epoch 并配合早停（patience=30），"
     " batch size 32，随机种子 42 保证可复现；优化器由框架按 batch size 自适应选择，学习率余弦退火。"
     "数据增强采用默认组合：Mosaic 四图拼接显著增加小目标场景多样性，HSV 色彩抖动模拟不同雾浓度下的色彩"
     "变化，水平翻转不改变交通场景语义；最后 10 个 epoch 关闭 Mosaic 以在真实分布上完成收敛。"
     "验证集用于每轮评估与最优权重选择，测试集仅在全部训练结束后使用一次。")
add_table(["超参数", "取值", "说明"],
          [["epochs / patience", "100 / 30", "配合早停自动终止"],
           ["batch size / imgsz", "32 / 640", "8 GB 显存下稳定运行"],
           ["optimizer / lr", "auto / 余弦退火", "由框架自适应确定"],
           ["数据增强", "Mosaic+HSV+翻转", "最后 10 epoch 关闭 Mosaic"],
           ["seed", "42", "保证实验可复现"]],
          cap="表 4-1　训练超参数设置")
h2("4.2　图像预处理流水线设计")
body("为将数字图像处理经典算法与检测器结合，本文实现了两种预处理流水线：CLAHE 自适应直方图均衡"
     "（LAB 空间亮度通道，clipLimit=2.0、网格 8×8）与暗通道先验去雾（15×15 最小滤波估计暗通道，"
     "前 0.1% 最亮像素估计大气光，透射率 ω=0.95 经 40 像素导向滤波细化，下限 0.1）。"
     "全数据集平均透射率介于 0.42~0.46，证实雾浓度普遍较高；去雾单图耗时约 185 毫秒，CLAHE 仅约 5 毫秒。"
     "两种算法分别以两种方式与检测器融合：推理端串联（模型不变，检测前逐图处理）与训练端融合"
     "（训练集整体预处理后重训同规模模型，测试同源），五种配置除预处理外网络结构与超参数完全一致，"
     "保证对比公平。各配置分别训练/评测，命名后缀 clahe 与 dcp。")
page_break()

# ================================================================== 第5章
v8n, v8s = ev["yolov8n"], ev["yolov8s"]
ep_n, t_n = train_info("yolov8n_fog")
ep_s, t_s = train_info("yolov8s_fog")
h1("第5章　实验结果与分析")
h2("5.1　训练过程分析")
body("图 5-1 给出 YOLOv8n 的训练曲线，各项损失平稳下降，验证损失在 60~80 epoch 后趋稳并轻微回升，"
     "早停与最优权重选择有效控制了过拟合。一个值得注意的现象是：轻量的 YOLOv8n 的验证集 mAP 始终略高于"
     " YOLOv8s（0.634 对 0.602），与“模型越大越好”的常规认知相反。其原因在于数据规模与模型容量的失配："
     "训练集仅 1700 余幅且多来自十段视频，场景多样性有限，容量更大的 YOLOv8s 更容易记住训练场景的特异性"
     "纹理而非学习泛化特征。两模型实际分别训练 " + str(ep_n) + " 与 " + str(ep_s) +
     f" 个 epoch（约 {t_n:.0f} 与 {t_s:.0f} 分钟）。")
figure("fig_train_curves_v8n.png", 14.6, "图 5-1　YOLOv8n 训练过程曲线")
h2("5.2　模型性能对比")
body(f"表 5-1 汇总了独立测试集（{n_test} 幅，均为训练未见场景）上的总体性能。YOLOv8n 以 mAP@0.5="
     f"{fmt(v8n['map50'])}、mAP@0.5:0.95={fmt(v8n['map'])} 全面略优于 YOLOv8s，而参数量仅为后者 28%、"
     "推理快约一倍。这说明在中小规模自建数据集上，应优先把算力预算投入数据质量与数量，而非盲目增大模型；"
     "同时两个模型精确率均明显高于召回率，漏检是主要错误模式，YOLOv8s 召回率更低，进一步印证其过拟合倾向。")
add_table(["模型", "参数量(M)", "P", "R", "mAP@0.5", "mAP@0.5:0.95", "推理(ms/帧)"],
          [["YOLOv8n", f"{v8n['params']/1e6:.1f}", fmt(v8n["precision"]), fmt(v8n["recall"]),
            fmt(v8n["map50"]), fmt(v8n["map"]), f"{v8n['speed']['inference']:.1f}"],
           ["YOLOv8s", f"{v8s['params']/1e6:.1f}", fmt(v8s["precision"]), fmt(v8s["recall"]),
            fmt(v8s["map50"]), fmt(v8s["map"]), f"{v8s['speed']['inference']:.1f}"]],
          cap="表 5-1　两模型在测试集上的总体性能")
figure("fig_model_compare.png", 12.5, "图 5-2　两模型总体指标对比")
h2("5.3　各类别检测性能分析")
body("各类别性能见表 5-2 与图 5-3。轿车作为多数类表现最好（YOLOv8n/YOLOv8s mAP@0.5 分别为 "
     f"{fmt(v8n['per_class']['car']['map50'])} 与 {fmt(v8s['per_class']['car']['map50'])}）；货车体积大、"
     "特征显著，精度亦可接受。规律性现象是：样本充足的轿车类上 YOLOv8s 略优，而少数类上优势反转——客车"
     f" mAP@0.5 从 YOLOv8n 的 {fmt(v8n['per_class']['bus']['map50'])} 降至 YOLOv8s 的 "
     f"{fmt(v8s['per_class']['bus']['map50'])}，说明大模型把有限容量优先用于记住多数类模式，"
     "少数类泛化反而受损。摩托车训练实例最少且目标极小，两模型 mAP@0.5 不足 0.25、召回率不足 0.3，"
     "是全部类别中最差的，单纯增大模型无法弥补数据层面的缺失。")
rows = []
for c in ["car", "bus", "truck", "motorcycle"]:
    rows.append([CN[c], str(cb[c]), fmt(v8n["per_class"][c]["P"]), fmt(v8n["per_class"][c]["R"]),
                 fmt(v8n["per_class"][c]["map50"]), fmt(v8s["per_class"][c]["P"]),
                 fmt(v8s["per_class"][c]["R"]), fmt(v8s["per_class"][c]["map50"])])
add_table(["类别", "训练实例数", "P(n)", "R(n)", "mAP50(n)", "P(s)", "R(s)", "mAP50(s)"],
          rows, cap="表 5-2　各类别检测性能（n=YOLOv8n，s=YOLOv8s）")
figure("fig_class_compare.png", 12.5, "图 5-3　各类别 mAP@0.5 对比")
figure("fig_confusion_v8s.png", 11.5, "图 5-4　YOLOv8s 测试集归一化混淆矩阵")
h2("5.4　图像预处理与检测器的融合方式对比")
body("表 5-3 汇总了五种配置的测试集性能，核心发现是预处理的价值取决于接入位置。训练端融合时，CLAHE 与"
     f"暗通道去雾分别将 mAP@0.5 提升至 {fmt(pipe['clahe_train']['map50'])} 与 {fmt(pipe['dcp_train']['map50'])}"
     f"（基线 {fmt(v8n['map50'])}，提升约 5.9 个百分点，mAP@0.5:0.95 相对提升约 15%）：预处理压缩了雾浓度差异"
     "带来的动态范围，等效于面向任务的归一化。推理端串联则精度不升反降（去雾时 mAP@0.5 仅 "
     f"{fmt(pipe['dcp']['map50'])}），原因是预处理后的图像偏离了检测器的训练分布；图 5-6 的定性对比中，"
     "同一密集车流场景原图与 CLAHE 流水线分别检出 50 与 51 个目标，去雾后仅 41 个。两种算法训练端提升几乎"
     "一致，而 CLAHE 耗时仅为去雾的 1/37，工程上推荐 CLAHE 作为训练端预处理方案；“先增强再检测”的收益"
     "必须与训练管线同源兑现。")
add_table(["配置", "P", "R", "mAP@0.5", "mAP@0.5:0.95", "预处理(ms/图)"],
          [["原图（基线）", fmt(v8n["precision"]), fmt(v8n["recall"]), fmt(v8n["map50"]), fmt(v8n["map"]), "0"],
           ["推理端 CLAHE", fmt(pipe["clahe"]["P"]), fmt(pipe["clahe"]["R"]), fmt(pipe["clahe"]["map50"]), fmt(pipe["clahe"]["map"]), "5"],
           ["推理端 DCP", fmt(pipe["dcp"]["P"]), fmt(pipe["dcp"]["R"]), fmt(pipe["dcp"]["map50"]), fmt(pipe["dcp"]["map"]), "185"],
           ["训练端 CLAHE", fmt(pipe["clahe_train"]["P"]), fmt(pipe["clahe_train"]["R"]), fmt(pipe["clahe_train"]["map50"]), fmt(pipe["clahe_train"]["map"]), "5"],
           ["训练端 DCP", fmt(pipe["dcp_train"]["P"]), fmt(pipe["dcp_train"]["R"]), fmt(pipe["dcp_train"]["map50"]), fmt(pipe["dcp_train"]["map"]), "185"]],
          cap="表 5-3　预处理与检测器两种融合方式的性能对比")
figure("fig_preprocess_all.png", 14.2, "图 5-5　五种配置的检测性能综合对比")
figure("fig_pipeline_vis.png", 15.0, "图 5-6　同一路段图像在三种推理端串联流水线下的检测结果")
h2("5.5　检测效果可视化与改进方向")
body("图 5-7 展示 YOLOv8n 的典型检测结果（置信度阈值 0.25）：中近距车辆可稳定检出且定位准确，"
     "被部分遮挡的车辆仍可检出；浓雾中远距离车辆仅剩模糊轮廓，出现明显漏检。图 5-8 的 PR 曲线在中等召回率"
     "区间快速下降，反映远距离小目标的置信度普遍偏低。综合分析，改进方向包括：提升输入分辨率或引入 P2 "
     "检测尺度以覆盖小目标；对客车、摩托车过采样或加权以缓解类别不均衡；将第 5.4 节的离线预处理升级为"
     "可学习的轻量去雾前端，与检测器端到端联合训练；扩充多场景测试集以获得更稳健的性能估计。")
figure("fig_detect_vis.png", 14.6, "图 5-7　YOLOv8n 测试集检测效果示例")
figure("fig_pr_v8n.png", 11.5, "图 5-8　YOLOv8n 各类别 PR 曲线")
page_break()

# ================================================================== 结论
h1("结论与展望")
body("本文完成了从数据治理到模型训练与评测的完整流程，主要结论有三。其一，公开数据集的治理质量直接决定"
     "实验可信度：本文发现 foggy 数据集非雾样本占 52.4%，Object Detect 数据集存在六个整图级伪目标类别与"
     "多处类别冗余，提出的“语义筛选+伪框剔除+类别统一+双重去重+按视频源分组划分”流水线为多源检测数据集"
     "合并提供了可复用范式。其二，在统一数据集上轻量的 YOLOv8n 取得 mAP@0.5=" + fmt(v8n['map50']) +
     "、mAP@0.5:0.95=" + fmt(v8n['map']) + "，全面优于参数量三倍多的 YOLOv8s，表明中小规模数据集与"
     "跨场景偏移条件下模型容量并非越大越好，且 v8n 每帧推理仅约 " + f"{v8n['speed']['inference']:.1f}" +
     " 毫秒，具备车载实时部署潜力。其三，占比 " + str(pct_small) + "% 的小目标与类别不均衡是核心瓶颈，"
     "数据缺陷难以靠模型容量弥补。本文的不足在于测试集规模较小、清洗依赖文件名规则，未开展去雾预处理与"
     "结构改进的对比实验，将作为后续切入点。")
page_break()

# ================================================================== 参考文献
h1("参考文献")
refs = [
    "Redmon J, Divvala S, Girshick R, et al. You Only Look Once: Unified, Real-Time Object Detection[C]//CVPR. "
    "Las Vegas: IEEE, 2016: 779-788.",
    "Jocher G, Chaurasia A, Qiu J. Ultralytics YOLOv8[CP/OL]. (2023-01-10). https://github.com/ultralytics/ultralytics.",
    "He K, Zhang X, Ren S, et al. Deep Residual Learning for Image Recognition[C]//CVPR. Las Vegas: IEEE, 2016: 770-778.",
    "Lin T Y, Dollár P, Girshick R, et al. Feature Pyramid Networks for Object Detection[C]//CVPR. "
    "Honolulu: IEEE, 2017: 936-944.",
    "Lin T Y, Goyal P, Girshick R, et al. Focal Loss for Dense Object Detection[C]//ICCV. Venice: IEEE, 2017: 2980-2988.",
    "Narasimhan S G, Nayar S K. Vision and the atmosphere[J]. International Journal of Computer Vision, 2002, 48(3): 233-254.",
    "He K, Sun J, Tang X. Single image haze removal using dark channel prior[J]. IEEE TPAMI, 2011, 33(12): 2341-2353.",
    "Zhu Q, Mai J, Shao L. A fast single image haze removal algorithm using color attenuation prior[J]. IEEE TIP, "
    "2015, 24(11): 3522-3533.",
    "Li B, Ren W, Fu D, et al. Benchmarking single-image dehazing and beyond[J]. IEEE TIP, 2018, 28(1): 492-505.",
    "Girshick R, Donahue J, Darrell T, et al. Rich feature hierarchies for accurate object detection and semantic "
    "segmentation[C]//CVPR. Columbus: IEEE, 2014: 580-587.",
    "Ren S, He K, Girshick R, et al. Faster R-CNN: Towards real-time object detection with region proposal networks[J]. "
    "IEEE TPAMI, 2017, 39(6): 1137-1149.",
    "Liu W, Anguelov D, Erhan D, et al. SSD: Single shot multibox detector[C]//ECCV. Amsterdam: Springer, 2016: 21-37.",
    "刘书刚, 张林坤, 杜昊东, 等. 雾天条件下改进YOLOv4的目标检测[J]. 系统仿真学报, 2023, 35(8).",
    "谷芳, 朱凯. YOLO-FOG雾天目标检测算法[J]. 装备机械, 2024(2).",
    "郭俊, 邵梦真, 陈昕羽, 等. 基于YOLOv8改进的雾天环境下车辆检测[J]. 软件工程, 2024(12).",
]
for i, r in enumerate(refs, 1):
    para(f"[{i}] {r}", size=10.5, indent=False, line=1.25)
page_break()

# ================================================================== 致谢
h1("致　　谢")
body("感谢《数字图像处理》课程构建了从成像机理、经典图像处理到深度学习目标检测的完整知识链条，"
     "感谢任课教师郝永静老师在大作业选题与规范写作方面的指导，也感谢 Roboflow Universe 社区贡献者提供的"
     "公开数据集。由于笔者水平有限，文中难免存在疏漏，恳请老师批评指正。")

out = os.path.join(ROOT, "reports", "数字图像处理大作业论文-精简版.docx")
doc.save(out)
print("saved:", out)
