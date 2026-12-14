# -*- coding: utf-8 -*-
"""
生成《基于YOLOv8的雾天道路车辆目标检测方法研究》毕业设计论文 docx
格式依据：苏州科技大学本科毕业设计（论文）模板
运行: E:/study/自然语言处理/nlp_lab/.venv/Scripts/python.exe scripts/gen_report.py
"""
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
pct_small = 65.4   # 由 visualize_dataset.py 输出

# ================================================================== 文档与样式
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
    para(text, cn="黑体", size=15, align=WD_ALIGN_PARAGRAPH.CENTER,
         indent=False, before=18, after=12)


def h2(text):
    para(text, cn="黑体", size=14, indent=False, before=10, after=6)


def h3(text):
    para(text, cn="黑体", size=12, indent=False, before=6, after=4)


def body(text):
    para(text, size=12)


def caption(text, before=2, after=8):
    para(text, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False,
         before=before, after=after)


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
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), "000000")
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
    """从 results.csv 读取实际训练轮数与累计耗时"""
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
    "雾、霾等低能见度天气会显著降低道路图像的对比度与清晰度，使基于视觉的辅助驾驶与交通监控系统对车辆的感知能力急剧"
    "下降，是智能交通领域亟待解决的现实问题。针对公开数据集中雾天样本稀缺、标注噪声大、小目标密集等难点，本文围绕基于"
    "深度学习的雾天车辆目标检测方法展开研究，主要工作如下：首先，分析了大气散射模型下雾天图像的退化机理，并对两个"
    " Roboflow 公开数据集（foggy 数据集与 Object Detect 多天气目标检测数据集）进行了系统的数据体检，发现其中混有大量"
    "沙尘、雨雪等非雾样本，且存在以整图形式标注的伪目标类别；其次，设计了数据清洗与合并流水线，按文件名语义与场景标签"
    "筛选雾天图像，剔除伪目标框，将类别体系统一为轿车、客车、货车、摩托车四类，采用 MD5 精确去重与 dHash 感知哈希近似"
    "去重，并按视频源分组划分训练集、验证集与测试集，有效避免了视频相邻帧造成的数据泄漏；再次，基于统一后的雾天车辆"
    f"数据集（共 {n_total} 幅图像、{n_box} 个标注框），分别训练了 YOLOv8n 与 YOLOv8s 两种规模的检测模型，"
    "并将 CLAHE 自适应直方图均衡与暗通道先验去雾两种经典数字图像处理算法以推理端串联和训练端融合两种方式"
    "与检测器结合。实验结果表明：其一，轻量的 YOLOv8n 在独立测试集上取得了"
    f" mAP@0.5={fmt(ev['yolov8n']['map50'])}、mAP@0.5:0.95={fmt(ev['yolov8n']['map'])} 的综合性能，反而优于容量更大的 YOLOv8s"
    f"（mAP@0.5={fmt(ev['yolov8s']['map50'])}），说明在小规模数据集与跨场景分布偏移条件下，"
    "模型容量并非越大越好；其二，预处理的价值取决于接入位置——融入训练管线时 CLAHE 与暗通道去雾使"
    f" mAP@0.5 分别提升至 {fmt(pipe['clahe_train']['map50'])} 与 {fmt(pipe['dcp_train']['map50'])}"
    "（提升约 5.9 个百分点），而仅在推理端串联反而因分布偏移降低精度；其三，数据集中占比 65.4% 的"
    "小尺度车辆目标与类别不均衡仍是召回率的主要瓶颈。"
    "本文的数据治理流程与对比实验分析可为恶劣天气条件下的目标检测研究提供参考。")
para(abs_cn, size=12)
para("", indent=False, size=6)
para("关键词　" + KEYWORDS, size=12, indent=False)
page_break()

# ================================================================== 英文摘要
para(TITLE_EN, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=8)
para("Abstract", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=6)
abs_en = (
    "Fog and haze significantly reduce the contrast and clarity of road images, which severely degrades the perception "
    "capability of vision-based driving assistance and traffic surveillance systems. Aiming at the problems of scarce "
    "foggy samples, noisy annotations and dense small objects in public datasets, this paper studies deep-learning "
    "based vehicle object detection in foggy scenes. First, the degradation mechanism of foggy images under the "
    "atmospheric scattering model is analyzed, and a systematic audit of two Roboflow public datasets is performed, "
    "which reveals non-fog samples of sandstorm, rain and snow as well as pseudo-object classes annotated as full-image "
    "boxes. Second, a data cleaning and merging pipeline is designed: foggy images are selected by filename semantics "
    "and scene tags, pseudo boxes are removed, the label space is unified into four vehicle categories, MD5 exact "
    "deduplication and dHash perceptual deduplication are applied, and the dataset is split by video source to avoid "
    "data leakage between adjacent frames. Third, YOLOv8n and YOLOv8s models are trained on the unified dataset "
    f"containing {n_total} images and {n_box} boxes. Experimental results show that the lightweight YOLOv8n achieves "
    f"the best overall performance on the independent test set with mAP@0.5 of {fmt(ev['yolov8n']['map50'])} and "
    f"mAP@0.5:0.95 of {fmt(ev['yolov8n']['map'])}, outperforming the larger YOLOv8s "
    f"(mAP@0.5 of {fmt(ev['yolov8s']['map50'])}), which indicates that model capacity does not always pay off under "
    "small-scale datasets and cross-scene distribution shift. Both models remain usable on small vehicle targets "
    f"which account for {pct_small}% of all instances, while the recall bottleneck caused by extremely small objects "
    "and class imbalance is evident. The data governance pipeline and comparative experiments in this paper can serve "
    "as a reference for object detection research under adverse weather conditions. Furthermore, two classic digital image processing algorithms, CLAHE and dark channel prior dehazing, are fused with the detector in two ways: when integrated into the training pipeline they raise mAP@0.5 to 0.543 and 0.542 respectively (about +5.9 points over the baseline), whereas serial connection only at inference degrades accuracy due to distribution shift.")
para(abs_en, size=12)
para("", indent=False, size=6)
para("Key words　" + KEYWORDS_EN, size=12, indent=False)
page_break()

# ================================================================== 目录
para("目　　录", cn="黑体", size=16, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=8)
toc_items = [
    ("第1章　绪论", 1), ("1.1　研究背景与意义", 2), ("1.2　国内外研究现状", 2),
    ("1.3　本文主要工作", 2), ("1.4　论文组织结构", 2),
    ("第2章　相关理论与技术基础", 1), ("2.1　雾天图像退化机理", 2),
    ("2.2　基于深度学习的目标检测技术", 2), ("2.3　YOLOv8 网络结构", 2),
    ("第3章　雾天车辆检测数据集构建", 1), ("3.1　原始数据集分析", 2),
    ("3.2　数据清洗与合并", 2), ("3.3　数据集划分与统计分析", 2),
    ("第4章　实验设计与模型训练", 1), ("4.1　实验环境与评价指标", 2),
    ("4.2　训练策略与超参数设置", 2), ("4.3　图像预处理流水线设计", 2),
    ("第5章　实验结果与分析", 1), ("5.1　训练过程分析", 2),
    ("5.2　模型性能对比", 2), ("5.3　各类别检测性能分析", 2),
    ("5.4　图像预处理与检测器的融合方式对比", 2),
    ("5.5　检测效果可视化与错误分析", 2),
    ("结论与展望", 1), ("参考文献", 1), ("致谢", 1),
]
for txt, lv in toc_items:
    p = para(txt, size=12, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
    if lv == 1:
        p.runs[0].font.bold = True
para("（说明：提交前请在 Word 中选中本页目录，使用“引用 → 目录 → 自动目录”替换为带页码的自动目录，"
     "本文所有章节标题均已设置大纲级别，可直接生成。）", size=9, indent=False, color=(192, 0, 0))
page_break()

# ================================================================== 第1章 绪论
h1("第1章　绪论")
h2("1.1　研究背景与意义")
body("随着智能交通系统与辅助驾驶技术的快速发展，基于车载摄像头的环境感知已经成为自动驾驶技术栈中不可或缺的一环。"
     "与激光雷达、毫米波雷达等传感器相比，视觉传感器成本低、分辨率高、语义信息丰富，但其性能高度依赖光照与天气条件。"
     "在雾、霾、沙尘等低能见度天气中，大气中的悬浮颗粒对光线产生强烈的吸收与散射作用，导致成像出现对比度下降、"
     "色彩偏移、边缘模糊与噪声放大等一系列退化现象。对于目标检测任务而言，这意味着远距离车辆目标的纹理与轮廓信息"
     "大量丢失，检测器更容易出现漏检与误检，直接威胁行车安全。")
body("雾天车辆检测的现实难点可以概括为三个方面。其一是成像退化：雾气对场景辐射的衰减随场景深度呈指数增长，"
     "远处车辆往往只剩下模糊的剪影，可供检测器利用的判别性特征极少。其二是小目标问题：车载视角下的车辆在图像中"
     "通常只占据很小的面积，本文对所用数据集的统计显示，约 " + str(pct_small) + "% 的车辆标注框在 640×640 输入下"
     "短边小于 32 像素，属于典型的小目标，小目标本身像素信息少、对定位误差敏感，是目标检测领域的公认难点。其三是数据"
     "问题：公开可用的雾天标注数据集数量有限，且不同来源的数据集在类别体系、标注规范上互不兼容，直接混合使用会引入"
     "系统性的标注噪声。因此，研究如何在治理好数据的前提下，选择合适的检测模型并客观评估其在雾天场景下的性能，"
     "具有明确的工程价值与教学意义。")
h2("1.2　国内外研究现状")
body("目标检测是计算机视觉的核心任务之一，其发展大致经历了两个阶段。第一阶段以传统方法为主，代表工作包括基于"
     "Haar 特征与 AdaBoost 的 VJ 检测器、基于方向梯度直方图（HOG）与支持向量机的行人检测方法，以及基于可变形部件模型"
     "（DPM）的检测框架，这类方法依赖人工设计的特征，泛化能力有限。第二阶段始于深度学习的兴起：Girshick 等提出的"
     " R-CNN[10] 将卷积神经网络引入目标检测，随后 Fast R-CNN、Faster R-CNN[11] 通过共享卷积特征与区域建议网络大幅"
     "提升了检测速度与精度，形成了“两阶段”检测范式；Redmon 等提出的 YOLO[1] 与 Liu 等提出的 SSD[12] 则将检测建模为"
     "端到端的回归问题，实现了实时检测，形成了“单阶段”检测范式。")
body("在 YOLO 系列的持续演进中，YOLOv8[2] 于 2023 年由 Ultralytics 发布，其采用无锚框（Anchor-Free）检测头、"
     " C2f 特征融合模块与 TaskAligned 动态标签分配策略，在检测精度与推理速度之间取得了良好平衡，成为当前工业界应用最"
     "广泛的检测框架之一。针对恶劣天气场景，国内学者也开展了大量研究：刘书刚等[13]将 DeblurGAN 与改进的 YOLOv4 结合，"
     "先去雾再检测；谷芳等[14]提出 YOLO-FOG 算法，在主干网络中引入 RepVGG 结构以提升雾天检测速度；郭俊等[15]针对"
     "雾天车辆检测提出了 CSM-YOLOv8，通过跨尺度特征融合提升小目标检测能力。这些工作大多聚焦于网络结构的改进，"
     "而对数据集本身的治理问题——例如伪目标标签、跨数据集类别冲突、视频帧数据泄漏等——讨论相对较少，"
     "这正是本文选择从数据视角切入的动因。")
h2("1.3　本文主要工作")
body("本文以“数据治理 + 模型对比”为主线，主要完成以下四项工作：")
body("（1）对两个公开数据集进行了完整的数据体检，量化分析了其类别分布、标注规范与图像来源构成，"
     "发现并验证了 Object Detect 数据集中 Fog、Night、Rain、snow 等类别实为整图级场景标签而非目标框，"
     "以及 foggy 数据集实际为沙尘、雨、雪、雾混合天气数据集等重要事实；")
body("（2）设计并实现了数据清洗与合并流水线，包括雾天样本筛选、伪目标框剔除、四类车辆标签统一、"
     " MD5 精确去重、dHash 感知哈希近似去重与按视频源分组的防泄漏划分，构建了统一的雾天车辆检测数据集；")
body("（3）基于该数据集分别训练了 YOLOv8n 与 YOLOv8s 两种规模的模型，系统阐述了训练环境、超参数与"
     "数据增强策略的设置依据；")
body("（4）在独立测试集上对两个模型进行了定量对比与可视化分析，包括训练曲线、各类别精度、"
     " PR 曲线、混淆矩阵与典型检测结果，并在此基础上讨论了误差来源与改进方向。")
h2("1.4　论文组织结构")
body("本文共分五章。第1章介绍研究背景、国内外研究现状与本文工作；第2章介绍雾天图像退化机理、"
     "深度学习目标检测的基本原理与 YOLOv8 的网络结构；第3章详细论述数据集的构建过程，包括数据体检、清洗合并与统计分析；"
     "第4章给出实验环境、评价指标与训练配置；第5章展示实验结果并进行深入分析；最后是结论与展望。")
page_break()

# ================================================================== 第2章
h1("第2章　相关理论与技术基础")
h2("2.1　雾天图像退化机理")
body("在计算机视觉领域，最常用的雾天成像模型是大气散射模型（Atmospheric Scattering Model）。Narasimhan 与 "
     "Nayar[6] 通过对大气中光辐射传输过程的研究，将雾天图像的退化过程描述为场景辐射的衰减与环境光的叠加，"
     "其数学表达为：")
para("I(x) = J(x)·t(x) + A·(1 − t(x))", cn="宋体", en="Times New Roman", size=12,
     align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
body("式中 I(x) 为观测到的雾天图像，J(x) 为无雾场景辐射（即希望恢复的清晰图像），A 为全球大气光，"
     " t(x) = e^(−βd(x)) 为场景透射率，β 为大气散射系数，d(x) 为场景深度。透射率随深度增加呈指数衰减，"
     "意味着距离相机越远的物体，其辐射到达相机时被衰减得越严重，同时被大气光淹没得越多。从检测任务的角度看，"
     "该模型揭示了雾天图像退化的两个关键特性：一是退化程度与场景深度强相关，同一幅图像中近处车辆清晰、"
     "远处车辆模糊，目标特征呈现显著的尺度与退化双梯度分布；二是整体对比度与色彩饱和度被系统性压缩，"
     "目标与背景的判别边界趋于模糊。")
body("针对雾天图像复原，经典的暗通道先验（Dark Channel Prior）方法[7]利用户外无雾图像在局部区域至少存在一个"
     "颜色通道取值极低的统计规律，估计透射率并进行去雾；Zhu 等[8]提出的颜色衰减先验通过场景深度与饱和度、亮度的差异"
     "估计雾浓度。这些方法为雾天图像的预处理提供了理论工具。但在深度学习检测框架中，显式的去雾预处理环节并非必需，"
     "检测器可以通过大规模雾天数据的学习自适应地适应退化分布，这也是本文选择直接在雾天数据上训练检测模型而非"
     "“先去雾再检测”方案的原因之一，两种技术路线的优劣将在第5章结合实验结果进一步讨论。")
h2("2.2　基于深度学习的目标检测技术")
body("基于深度学习的目标检测模型通常由三部分组成：骨干网络（Backbone）负责从输入图像中提取多层次特征；"
     "颈部网络（Neck）负责多尺度特征的融合与传递；检测头（Head）负责在融合后的特征上完成分类与回归。"
     "骨干网络的发展以 ResNet[3] 提出的残差连接为代表，残差结构解决了深层网络的梯度消失问题，使得"
     "几十层甚至上百层的特征提取器成为可能。多尺度特征融合方面，Lin 等[4]提出的特征金字塔网络（FPN）"
     "通过自顶向下的侧向连接将深层语义信息传递到浅层，显著提升了小目标的检测能力。")
body("训练目标的演进同样重要。Lin 等[5]提出的 Focal Loss 通过降低易分样本的损失权重，解决了单阶段检测器"
     "正负样本极度不均衡的问题；GIoU、DIoU、CIoU 等交并比变体损失则从定位质量角度改进了边界框回归。"
     "在标签分配策略上，从早期的固定 IoU 阈值分配发展到动态分配，根据分类得分与定位质量的加权结果动态决定"
     "正样本归属，使训练更加稳定。这些技术共同构成了现代单阶段检测器的基础。")
h2("2.3　YOLOv8 网络结构")
body("YOLOv8[2] 是 Ultralytics 于 2023 年发布的单阶段目标检测框架，提供 n/s/m/l/x 五种规模的模型，"
     "通过深度倍率与宽度倍率控制网络容量。其网络结构有以下特点：")
body("（1）骨干网络：沿用跨阶段局部网络（CSP）思想并进行了改进，将早期版本中的 C3 模块替换为 C2f 模块。"
     "C2f 在模块内部引入更多的跨层分支连接，将每个瓶颈层的输出都汇入最终特征，在保持轻量化的同时获得了更丰富的"
     "梯度流，有利于小目标特征的保留。")
body("（2）颈部网络：采用 PAN-FPN 结构，自顶向下与自底向上双向融合，兼顾深层语义信息与浅层定位细节信息。"
     "本文使用的 yolov8n 与 yolov8s 模型均输出 P3、P4、P5 三个尺度的特征图，其中 P3 尺度（下采样 8 倍）"
     "专门负责小目标检测，对本文数据集中占比极高的远距离小车辆尤为重要。")
body("（3）检测头：采用解耦头（Decoupled Head）设计，将分类与回归分支分离；取消锚框，直接在每个特征位置"
     "预测边界框的四个距离量，并使用分布焦点损失（DFL）对边界框位置的概率分布进行建模，提高了定位精度。")
body("（4）损失函数：分类分支采用带类别权重的二元交叉熵，回归分支由 CIoU 损失与 DFL 损失组成；"
     "训练时的正负样本分配采用 TaskAlignedAssigner，依据分类得分与 IoU 的加权组合动态选取正样本。"
     "推理阶段采用非极大值抑制（NMS）去除冗余检测框。")
page_break()

# ================================================================== 第3章
h1("第3章　雾天车辆检测数据集构建")
h2("3.1　原始数据集分析")
body("本文选用两个来自 Roboflow Universe 的公开数据集作为数据源。第一个是 foggy 数据集"
     "（workspace: hoang-bao-minh/foggy-yp1jt，v1），共 1873 幅图像，标注四类车辆目标"
     "（bus、car、motorcycle、truck），共 11241 个标注框。经逐幅分析其文件命名规律发现，该数据集"
     "名为 foggy，实际却是混合恶劣天气数据集：其中 891 幅为行车记录仪拍摄的视频帧（GOPR0475 至 GOPR0480、"
     "GP010475 至 GP020478 共 12 段视频），内容为真实雾天道路场景；其余 982 幅按命名可分为 foggy（102 幅）、"
     " haze（94 幅）、mist（82 幅）、sand_storm（217 幅）、snow_storm（203 幅）、rain_storm（195 幅）、"
     " sand_storm_g2（52 幅）与 dusttornado（36 幅）等八类，即有超过一半的图像并非雾天场景。若不加筛选地"
     "将其作为雾天数据使用，将给模型学习引入严重的分布噪声。")
body("第二个是 Object Detect 多天气目标检测数据集（workspace: object-detection-in-weather-condition，"
     " v1），共 6000 幅图像，训练集 4204 幅、验证集 901 幅、测试集 895 幅，标注 23 个类别。数据体检揭示了两个"
     "关键问题。第一，类别体系存在严重冗余与混淆：Road light 与 RoadLight 语义相同却作为两个独立类别存在，"
     " objects 仅出现 1 次，属于明显的标注错误；Person 与 Pedestrian、Motorbike 与 Bicycle 等类别边界模糊。"
     "第二，也是更关键的一点，经统计验证，Fog、Night、Rain、snow、sand、Fresh 六个类别的标注框面积中位数均为"
     " 640×640，即整幅图像大小（99% 以上的实例框宽高均大于图像尺寸的 98%），说明它们本质上是图像级的场景属性"
     "标签，被人为“画”成了目标框。这类伪目标框若参与训练，将迫使检测器把整幅雾景学为一个“目标”，"
     "严重干扰真实车辆目标的特征学习。")
add_table(["统计项", "foggy 数据集", "Object Detect 数据集"],
          [["图像总数", "1873", "6000"],
           ["标注框总数", "11241", "68269"],
           ["类别数", "4", "23"],
           ["真实目标类别", "4 类车辆", "17 类目标"],
           ["场景伪类别", "无", "6 个（Fog/Night/Rain/snow/sand/Fresh）"],
           ["非雾天气样本", "约 982 幅（52.4%）", "雨/雪/沙尘等约 2900 幅"],
           ["图像来源", "行车记录仪视频帧 + 网络图片", "网络图片（以街景、新闻图为主）"]],
          cap="表 3-1　两个原始数据集的对比")
h2("3.2　数据清洗与合并")
h3("3.2.1　雾天样本筛选")
body("两个数据集的合并首先需要解决“哪些图像真正属于雾天”的判定问题。本文采用文件名语义与场景标签相结合的"
     "双重筛选策略。对 foggy 数据集：保留 12 段行车记录仪视频帧（经抽样目视确认均为雾天道路场景）以及文件名以"
     " foggy、haze、mist 开头的 278 幅图像，剔除文件名以 sand_storm、snow_storm、rain_storm、dusttornado 开头的"
     " 704 幅非雾样本。对 Object Detect 数据集：利用其 Fog 场景标签作为图像级筛选条件，仅保留含有 Fog 整图标签的"
     " 944 幅图像；需要说明的是，该数据集中同时含有 Night、Rain 等其他场景标签的图像并未被保留，"
     "因为它们不属于本文定义的雾天范畴。")
h3("3.2.2　伪目标框剔除与类别统一")
body("对筛选后的 Object Detect 图像，剔除全部六个场景伪类别的标注框，仅保留真实目标类别。考虑到 foggy "
     "数据集仅标注车辆目标，若在 Object Detect 子集中保留行人、交通标志等类别，将在 1169 幅 foggy 图像上形成"
     "系统性的漏标（即目标存在但无标注），这类标签噪声会导致模型在训练中受到“把真实目标当作背景”的矛盾监督，"
     "显著损害检测精度。因此本文将合并后的类别体系统一为两数据集标注范围的交集，即轿车（car）、客车（bus）、"
     "货车（truck）、摩托车（motorcycle）四类，具体映射关系为：Car→car、Bus→bus、Truck→truck、"
     " Motorbike→motorcycle。该决策保证了两个数据源在监督信号上的完全一致。")
h3("3.2.3　去重")
body("视频帧数据具有强时序相关性，相邻帧之间的图像差异极小，若同时保留会造成数据冗余并虚增有效数据量。"
     "本文采用两级去重策略：第一级使用 MD5 摘要对图像文件做精确去重，共发现 0 幅完全重复图像；第二级使用"
     "差值哈希（dHash）做感知级近似去重，将每幅图像缩放为 9×8 灰度图，比较相邻像素亮度得到 64 位哈希值，"
     "同组内汉明距离不超过 4 的图像视为近似重复。该步骤共移除 13 幅近似重复帧，主要来自相邻视频帧。"
     "最终得到候选图像 1990 幅、去重后 1977 幅。")
h3("3.2.4　数据泄漏防护与划分")
body("数据划分是实验设计中容易被忽视但影响评价可信度的环节。foggy 数据集的视频帧具有明显的时序连续性，"
     "若按图像粒度随机划分，同一段视频的第 N 帧可能出现在训练集而第 N+1 帧出现在测试集，模型只需“记住”该场景"
     "即可在测试集上获得虚高精度，这种数据泄漏会使评价结果失去意义。为此，本文对视频帧采用按视频源整段划分的"
     "策略：12 段视频中，10 段划入训练集，GOPR0479 划入验证集，GOPR0480 划入测试集，确保测试集视频与训练集视频"
     "来自完全不同的拍摄场景。对其余单幅图像，先按文件名前缀分组（避免同一来源图像跨集），再以组为单位按"
     " 8:1:1 比例随机划分。")
h2("3.3　数据集划分与统计分析")
body(f"最终构建的雾天车辆检测数据集共 {n_total} 幅图像、{n_box} 个标注框，其中训练集 {n_train} 幅"
     f"（{n_box_train} 个框）、验证集 {n_val} 幅、测试集 {n_test} 幅。图 3-1 给出了训练集各类别实例数与"
     "整体划分比例。可以明显看出类别不均衡问题：训练集中轿车实例多达 7368 个，占全部实例的 85.4%，"
     "而摩托车仅 63 个，两者相差超过 100 倍；客车 186 个，与轿车相比也严重偏少。这一分布与真实交通场景一致，"
     "但为少数类别的检测带来了挑战。")
figure("fig_dataset_stat.png", 14.2, "图 3-1　数据集类别分布与划分比例")
body(f"图 3-2 展示了训练集标注框的尺寸分布。统计显示，{pct_small}% 的标注框在 640×640 输入分辨率下"
     "短边小于 32 像素，框宽中位数仅 23.5 像素、高中位数 29.5 像素，属于 COCO 标准定义下的小目标；"
     "另有相当比例的目标短边不足 16 像素。远距离车辆在雾气衰减与低分辨率的双重作用下仅剩数十个像素的有效信息，"
     "这构成了本任务最核心的技术难点。")
figure("fig_box_size.png", 10.5, "图 3-2　训练集标注框尺寸分布（对数坐标）")
body("图 3-3 展示了数据集中典型的雾天样例。可以看到，近距离车辆尚保有基本轮廓与色彩信息，而远距离车辆"
     "几乎完全融入灰白色背景，仅能依靠位置先验与微弱的边缘信息进行判别。此外值得注意的是，"
     "抽样目视检查发现文件名以 mist 开头的部分图像实际内容为雪景，说明源数据集的命名本身存在噪声，"
     "这类残留噪声的占比不高，但体现了真实公开数据集“标注即有噪声”的普遍现实。")
figure("fig_samples.png", 14.6, "图 3-3　数据集典型样例（不同划分与天气条件）")
page_break()

# ================================================================== 第4章
h1("第4章　实验设计与模型训练")
h2("4.1　实验环境与评价指标")
body("实验硬件平台为笔记本电脑，配置 NVIDIA GeForce RTX 4070 Laptop GPU（8 GB 显存）；软件环境为"
     " Windows 11 64 位操作系统、Python 3.13、PyTorch 2.6.0（CUDA 12.4）与 Ultralytics 8.4.204。"
     "所有训练与评测均在 GPU 上完成，并启用混合精度训练（AMP）以降低显存占用、提升训练速度。")
add_table(["配置项", "参数"],
          [["GPU", "NVIDIA GeForce RTX 4070 Laptop GPU（8 GB）"],
           ["操作系统", "Windows 11 64 位"],
           ["Python / PyTorch", "3.13 / 2.6.0+cu124"],
           ["检测框架", "Ultralytics YOLOv8（8.4.204）"],
           ["输入分辨率", "640 × 640"],
           ["预训练权重", "COCO 预训练 yolov8n.pt / yolov8s.pt"]],
          cap="表 4-1　实验环境配置")
body("目标检测的性能评价采用 Pascal VOC 与 COCO 标准指标。以轿车类为例，检测框与真实框的交并比"
     "（IoU）大于等于 0.5 且类别正确的检测结果计为真正例（TP），据此计算精确率 P = TP/(TP+FP) 与召回率"
     " R = TP/(TP+FN)，绘制 PR 曲线并求其包围面积即得该类别的 AP。mAP@0.5 为全部类别 AP 在 IoU 阈值 0.5 下的"
     "均值，mAP@0.5:0.95 则在 IoU 阈值从 0.5 到 0.95（步长 0.05）的十个阈值下分别计算 AP 后取均值，"
     "后者对定位精度的要求更严格，是更综合的评价指标。本文以 mAP@0.5 与 mAP@0.5:0.95 作为主要对比指标。")
h2("4.2　训练策略与超参数设置")
body("本文分别训练 YOLOv8n（参数量约 3.1 M，8.6 GFLOPs）与 YOLOv8s（参数量约 11.2 M，28.6 GFLOPs）"
     "两个模型，以对比网络容量对雾天检测性能的影响。两者均使用 COCO 数据集预训练权重进行迁移学习，"
     "训练 100 个 epoch，batch size 为 32，随机种子固定为 42 以保证可复现性，早停耐心值设为 30 个 epoch。"
     "优化器为自动选择模式，采用余弦退火学习率调度，初始学习率与动量等参数由框架按 batch size 自适应确定。"
     "损失加权方面，框架默认的框损失、分类损失与 DFL 损失权重分别为 7.5、0.5 与 1.5。")
add_table(["超参数", "取值", "说明"],
          [["epochs", "100", "训练轮数，配合早停（patience=30）"],
           ["batch size", "32", "在 8 GB 显存下稳定运行（占用约 4.5 GB）"],
           ["imgsz", "640", "与原始数据集分辨率一致，避免二次缩放损失"],
           ["optimizer", "auto", "由框架根据 batch size 自适应选择"],
           ["lr0 / lrf", "auto / 0.01", "初始学习率 / 最终学习率系数，余弦退火"],
           ["数据增强", "默认组合", "Mosaic 拼接、HSV 色彩抖动、水平翻转、随机缩放平移"],
           ["close_mosaic", "10", "最后 10 个 epoch 关闭 Mosaic 以稳定收敛"],
           ["seed", "42", "随机种子，保证实验可复现"]],
          cap="表 4-2　训练超参数设置")
body("数据增强采用 Ultralytics 默认组合。其中 Mosaic 增强将四幅图像拼接为一幅，能够显著增加小目标的"
     "出现场景多样性，对本文数据集中占比 65% 以上的小目标具有积极作用；HSV 色彩空间的色度、饱和度、明度抖动"
     "模拟了不同雾浓度下的色彩变化，有利于模型适应雾天图像的低饱和特性；水平翻转不改变交通场景的语义合理性。"
     "训练最后 10 个 epoch 关闭 Mosaic，让模型在真实分布上完成最终收敛，这是 YOLO 系列的推荐做法。"
     "验证集用于每个 epoch 结束后的性能评估与最优权重选择，测试集在全部训练完成后仅使用一次，"
     "用于最终的独立评估。")
h2("4.3　图像预处理流水线设计")
body("为考察数字图像处理经典算法与深度学习检测器的结合方式，本文在第2章理论的基础上设计并实现了两种"
     "预处理流水线。其一是 CLAHE 自适应直方图均衡：将图像转换至 LAB 色彩空间，仅对亮度通道应用"
     " clipLimit=2.0、网格 8×8 的 CLAHE，避免对色彩通道的过度增强；其二是暗通道先验去雾：按第2章大气散射"
     "模型，以 15×15 最小值滤波估计暗通道，取暗通道最亮的前 0.1% 像素估计大气光 A，透射率取 "
     "ω=0.95 并经 40 像素半径的导向滤波细化，恢复时透射率下限取 0.1。对全数据集统计，"
     "图像平均透射率介于 0.42 至 0.46 之间，证实了雾浓度的普遍性；去雾单图耗时约 185 毫秒，"
     "而 CLAHE 仅约 5 毫秒。")
body("预处理与检测器存在两种本质不同的融合方式，本文分别实验：其一为推理端串联，即检测器保持不变"
     "（第5.2节训练的原图模型），仅在每幅测试图像送入网络前执行预处理，对应"
     "“图像增强→检测”的经典串联结构；其二为训练端融合，即将整个训练集（含验证、测试集）统一预处理后"
     "重新训练同规模模型，使训练与测试分布同源。五种配置（原图基线、推理端 CLAHE、推理端去雾、"
     "训练端 CLAHE、训练端去雾）除预处理方式外，网络结构、超参数与随机种子完全一致，保证了对比的公平性。")
page_break()
v8n, v8s = ev["yolov8n"], ev["yolov8s"]
ep_n, t_n = train_info("yolov8n_fog")
ep_s, t_s = train_info("yolov8s_fog")
ep_c, t_c = train_info("yolov8n_fog_clahe")
ep_d, t_d = train_info("yolov8n_fog_dcp")
h1("第5章　实验结果与分析")
h2("5.1　训练过程分析")
body("图 5-1 与图 5-2 分别给出了 YOLOv8n 与 YOLOv8s 的训练曲线，包括三项训练损失、两项验证损失以及"
     "精确率、召回率、mAP@0.5、mAP@0.5:0.95 随 epoch 的变化。两个模型的各项损失均平稳下降，"
     "验证损失在约 60 至 80 个 epoch 后趋于稳定并出现轻微回升，说明训练后期出现了轻度的过拟合倾向，"
     "早停机制与最优权重选择（按验证集 mAP 保存 best.pt）有效控制了这一趋势。")
figure("fig_train_curves_v8n.png", 14.6, "图 5-1　YOLOv8n 训练过程曲线")
figure("fig_train_curves_v8s.png", 14.6, "图 5-2　YOLOv8s 训练过程曲线")
body("对比两条验证集 mAP 曲线可以发现一个值得注意的现象：轻量的 YOLOv8n 始终略高于 YOLOv8s，"
     "最终验证集 mAP@0.5 分别为 0.634 与 0.602。这一与常规认知相反的现象源于数据规模与模型容量的失配："
     "本文训练集仅 1700 余幅图像，其中大部分来自十段行车记录仪视频，场景多样性有限，"
     "参数量更大的 YOLOv8s 拟合能力更强，但也更容易记住训练场景的特异性纹理而非学习泛化的车辆特征。"
     "受早停机制控制，两个模型实际分别训练了 "
     f"{ep_n} 个与 {ep_s} 个 epoch（耗时约 {t_n:.0f} 分钟与 {t_s:.0f} 分钟），"
     "最优权重按验证集 mAP 自动选取。在移动级 GPU 上这一训练成本完全可以接受，"
     "体现了 YOLO 框架在训练效率上的优势。")
h2("5.2　模型性能对比")
body(f"表 5-1 汇总了两个模型在独立测试集（{n_test} 幅图像，全部来自训练集未见的拍摄场景）上的总体性能。"
     f"结果显示，轻量的 YOLOv8n 以 mAP@0.5={fmt(v8n['map50'])}、mAP@0.5:0.95={fmt(v8n['map'])} 全面"
     f"略优于 YOLOv8s（mAP@0.5={fmt(v8s['map50'])}、mAP@0.5:0.95={fmt(v8s['map'])}），"
     f"而其参数量仅为后者的 {fmt(v8n['params']/v8s['params']*100, 0)}%，推理速度快约 "
     f"{fmt(v8s['speed']['inference']/v8n['speed']['inference'], 1)} 倍。"
     "这一结果与“模型越大精度越高”的普遍经验相悖，其根本原因在第5.1节已经指出：在数据规模有限、"
     "且测试集场景与训练集存在分布偏移的条件下，更大容量的模型更容易过拟合训练场景的特异性特征，"
     "泛化能力反而受损。对实际工程而言，这意味着在中小规模自建数据集上部署检测时，"
     "应优先尝试轻量模型，把算力预算留给数据质量与数据量的提升，而非盲目堆叠模型容量。")
add_table(["模型", "参数量(M)", "精确率 P", "召回率 R", "mAP@0.5", "mAP@0.5:0.95", "推理速度(ms/帧)"],
          [["YOLOv8n", f"{v8n['params']/1e6:.1f}", fmt(v8n["precision"]), fmt(v8n["recall"]),
            fmt(v8n["map50"]), fmt(v8n["map"]), f"{v8n['speed']['inference']:.1f}"],
           ["YOLOv8s", f"{v8s['params']/1e6:.1f}", fmt(v8s["precision"]), fmt(v8s["recall"]),
            fmt(v8s["map50"]), fmt(v8s["map"]), f"{v8s['speed']['inference']:.1f}"]],
          cap="表 5-1　两个模型在测试集上的总体性能对比")
figure("fig_model_compare.png", 12.5, "图 5-3　两模型总体指标对比")
body("值得注意的是，两个模型的精确率均高于召回率（YOLOv8n：" + fmt(v8n["precision"]) + " 对 "
     + fmt(v8n["recall"]) + "），说明模型倾向于“少而准”的检测输出，漏检是主要的错误模式。"
     "结合第3章的数据分析，造成召回率偏低的原因主要有三：其一，测试集视频场景的雾浓度与训练集不同，"
     "存在分布偏移；其二，远距离极小目标的像素信息不足；其三，类别不均衡使少数类别的召回率被拉低。"
     "此外，YOLOv8s 的召回率（" + fmt(v8s["recall"]) + "）明显低于 YOLOv8n，"
     "说明容量更大的模型在跨场景推理时更为保守，进一步印证了其过拟合倾向。")
h2("5.3　各类别检测性能分析")
body("表 5-2 与图 5-4 给出了各类别的详细检测指标。轿车作为多数类，两个模型均取得了最好的性能"
     f"（YOLOv8n / YOLOv8s 的 mAP@0.5 分别为 {fmt(v8n['per_class']['car']['map50'])} 与 "
     f"{fmt(v8s['per_class']['car']['map50'])}），这与其训练样本充足、外观模式多样直接相关。"
     "货车虽然实例数仅为轿车的约七分之一，但其体积大、特征显著，"
     f"仍获得了可接受的精度（mAP@0.5 约 {fmt(v8n['per_class']['truck']['map50'])}）。"
     "进一步对比可以发现一个有规律的现象：在样本充足的轿车类上，容量更大的 YOLOv8s 略占优势；"
     "而在少数类上优势发生反转——客车类的 mAP@0.5 从 YOLOv8n 的 "
     f"{fmt(v8n['per_class']['bus']['map50'])} 下降到 YOLOv8s 的 {fmt(v8s['per_class']['bus']['map50'])}。"
     "这再次说明在数据受限的条件下，大模型把有限的容量优先“记住了”多数类的模式，"
     "少数类的泛化能力反而受损，容量增益无法自动转化为整体精度增益。")
rows = []
for c in ["car", "bus", "truck", "motorcycle"]:
    rows.append([CN[c], str(cb[c]),
                 fmt(v8n["per_class"][c]["P"]), fmt(v8n["per_class"][c]["R"]),
                 fmt(v8n["per_class"][c]["map50"]), fmt(v8s["per_class"][c]["P"]),
                 fmt(v8s["per_class"][c]["R"]), fmt(v8s["per_class"][c]["map50"])])
add_table(["类别", "训练集实例数", "P(n)", "R(n)", "mAP50(n)", "P(s)", "R(s)", "mAP50(s)"],
          rows, cap="表 5-2　各类别检测性能对比（n=YOLOv8n，s=YOLOv8s）")
figure("fig_class_compare.png", 12.5, "图 5-4　各类别 mAP@0.5 对比")
body("客车与摩托车两类的问题则充分暴露了类别不均衡的影响。客车在训练集中仅 " + str(cb["bus"]) +
     " 个实例，验证集与测试集中更是分别只有 6 个与 11 个，极少的测试样本使该类别的指标波动很大；"
     "摩托车训练实例最少（" + str(cb["motorcycle"]) + " 个），且雾天中的摩托车目标面积极小，"
     f"两个模型在该类别的 mAP@0.5 分别仅为 {fmt(v8n['per_class']['motorcycle']['map50'])} 与 "
     f"{fmt(v8s['per_class']['motorcycle']['map50'])}，召回率更是低至 {fmt(v8n['per_class']['motorcycle']['R'])} 与 "
     f"{fmt(v8s['per_class']['motorcycle']['R'])}，是全部类别中最差的。这一结果与文献中的普遍结论一致："
     "当某类别实例数不足时，无论模型容量大小，检测性能都会受到显著制约，单纯增大模型无法弥补数据层面的缺失。")
body("图 5-5 给出了 YOLOv8s 在测试集上的归一化混淆矩阵。对角线元素表示各类别被正确分类的比例，"
     "非对角线的混淆主要发生在轿车与货车之间——两者的雾天外观在低分辨率下存在相似性，"
     "而客车的混淆情况受样本量影响更为明显。")
figure("fig_confusion_v8s.png", 11.5, "图 5-5　YOLOv8s 测试集归一化混淆矩阵")
h2("5.4　图像预处理与检测器的融合方式对比")
body("表 5-3 汇总了五种配置在各自测试集上的性能。最核心的发现是：预处理的价值取决于其与训练管线的"
     "融合方式。当 CLAHE 或暗通道去雾在训练端融入（训练与测试分布同源）时，两种算法均带来显著提升："
     f" CLAHE 达到 mAP@0.5={fmt(pipe['clahe_train']['map50'])}、mAP@0.5:0.95={fmt(pipe['clahe_train']['map'])}，"
     f"暗通道去雾达到 mAP@0.5={fmt(pipe['dcp_train']['map50'])}、mAP@0.5:0.95={fmt(pipe['dcp_train']['map'])}，"
     f"相对原图基线（{fmt(v8n['map50'])}）分别提升 {fmt((pipe['clahe_train']['map50']-v8n['map50'])*100, 1)} 与 "
     f"{fmt((pipe['dcp_train']['map50']-v8n['map50'])*100, 1)} 个百分点，更严格的 mAP@0.5:0.95 相对提升约 "
     f"{fmt((pipe['clahe_train']['map']-v8n['map'])/v8n['map']*100, 0)}%。直观解释是：预处理压缩了雾浓"
     "度差异带来的亮度与对比度动态范围，使网络更容易学习跨场景一致的车辆特征，等效于一种面向任务的数据归一化。")
add_table(["配置", "P", "R", "mAP@0.5", "mAP@0.5:0.95", "预处理耗时(ms/图)"],
          [["原图（基线）", fmt(v8n["precision"]), fmt(v8n["recall"]), fmt(v8n["map50"]),
            fmt(v8n["map"]), "0"],
           ["推理端 CLAHE", fmt(pipe["clahe"]["P"]), fmt(pipe["clahe"]["R"]),
            fmt(pipe["clahe"]["map50"]), fmt(pipe["clahe"]["map"]), "5"],
           ["推理端 DCP 去雾", fmt(pipe["dcp"]["P"]), fmt(pipe["dcp"]["R"]),
            fmt(pipe["dcp"]["map50"]), fmt(pipe["dcp"]["map"]), "185"],
           ["训练端 CLAHE", fmt(pipe["clahe_train"]["P"]), fmt(pipe["clahe_train"]["R"]),
            fmt(pipe["clahe_train"]["map50"]), fmt(pipe["clahe_train"]["map"]), "5"],
           ["训练端 DCP 去雾", fmt(pipe["dcp_train"]["P"]), fmt(pipe["dcp_train"]["R"]),
            fmt(pipe["dcp_train"]["map50"]), fmt(pipe["dcp_train"]["map"]), "185"]],
          cap="表 5-3　预处理与检测器两种融合方式的性能对比")
figure("fig_preprocess_all.png", 14.2, "图 5-6　五种配置的检测性能综合对比")
body("与之形成鲜明对照的是推理端串联：同一模型面对预处理后的测试图像，精度不升反降，CLAHE 使 mAP@0.5 降至 "
     f"{fmt(pipe['clahe']['map50'])}，去雾更是大幅降至 {fmt(pipe['dcp']['map50'])}。原因在于分布偏移："
     "检测器在真实雾天图像上训练，其特征提取器适应的是低对比度、低饱和度的输入分布，而预处理后的图像"
     "（尤其去雾后偏暗、高饱和）偏离了训练分布，网络反而失配。图 5-7 的定性对比直观呈现了这一现象："
     "同一路段密集车流图像上，原图与 CLAHE 流水线分别检出 50 与 51 个目标，而去雾流水线仅检出 41 个。")
figure("fig_pipeline_vis.png", 15.0, "图 5-7　同一路段图像在三种推理端串联流水线下的检测结果")
body("这组对照实验给出两点结论。其一，“先增强/去雾再检测”的提升必须与训练管线同源兑现，"
     "把预处理仅当作推理阶段的临时补救对已训练模型是伪增强；其二，CLAHE 与暗通道去雾的提升幅度几乎一致"
     "（mAP@0.5 仅差 0.001），而前者耗时只有后者的 1/37，从工程角度推荐 CLAHE 作为训练端预处理方案；"
     "暗通道去雾的价值更多体现在提供可解释的物理模型视角，以及为无标注场景的图像规范化提供工具。"
     "需要说明的是，本文的去雾为离线全图处理，若追求实时性，未来可设计可学习的轻量去雾前端与检测器"
     "端到端联合优化，使预处理网络在训练中直接面向检测目标自适应。")
h2("5.5　检测效果可视化与错误分析")
body("图 5-8 展示了 YOLOv8n 基线模型在测试集典型图像上的检测结果（置信度阈值 0.25）。"
     "可以观察到：中近距离车辆基本都能被稳定检出且定位准确；同向行驶的车流中，"
     "被前车部分遮挡的车辆仍可被检出；而在浓雾条件下，远距离车辆仅呈现模糊轮廓，"
     "模型出现了明显的漏检，个别远车即使检出，置信度也显著降低。")
figure("fig_detect_vis.png", 14.6, "图 5-6　YOLOv8s 测试集检测效果示例")
body("图 5-9 给出了两模型的 PR 曲线。曲线在中等召回率区间出现明显下降，反映出行驶场景中"
     "远距离小目标在置信度排序中处于劣势：模型对这类目标输出的置信度普遍偏低，"
     "提高召回必然引入更多误检。")
figure("fig_pr_v8n.png", 11.5, "图 5-8　YOLOv8n 各类别 PR 曲线")
figure("fig_pr_v8s.png", 11.5, "图 5-9　YOLOv8s 各类别 PR 曲线")
body("综合上述实验现象，本文总结出以下改进方向：其一，针对极小目标，可将输入分辨率提升至 960 甚至 1280，"
     "或引入 P2 检测尺度（下采样 4 倍），以更细的特征图覆盖小目标，代价是计算量成倍增长；"
     "其二，针对类别不均衡，可采用过采样、类别加权损失或离线数据增广补充客车与摩托车的训练样本；"
     "其三，第 5.4 节的离线预处理已验证训练端融合的价值，未来可设计可学习的轻量去雾网络作为即插即用前端，"
     "与检测器端到端联合训练，使增强方向直接面向检测目标自适应；其四，测试集仅覆盖单一视频场景，"
     "后续应扩充测试来源以获得更稳健的性能估计；其五，可对比 YOLOv11、RT-DETR 等更新的检测框架在同等"
     "数据条件下的表现。")
page_break()

# ================================================================== 结论
h1("结论与展望")
body("本文围绕雾天道路场景下的车辆目标检测问题，完成了从数据治理到模型训练与评测的完整实验流程。"
     "主要结论如下：")
body("（1）公开数据集的治理质量直接决定实验结论的可信度。本文对两个 Roboflow 数据集的体检发现，"
     " foggy 数据集实为混合恶劣天气数据集（非雾样本占 52.4%），Object Detect 数据集存在六个整图级伪目标"
     "类别与多处类别冗余。若不加处理直接训练，这些噪声将系统性污染模型学习。本文提出的“语义筛选 + 伪框剔除 + "
     "类别统一 + 双重去重 + 按视频源分组划分”流水线，为多源检测数据集的合并提供了一个可复用的治理范式。")
body(f"（2）在统一的雾天车辆数据集（{n_total} 幅图像、{n_box} 个标注框）上，轻量的 YOLOv8n 取得了 "
     f" mAP@0.5={fmt(v8n['map50'])}、mAP@0.5:0.95={fmt(v8n['map'])} 的检测性能，全面优于参数量为其三倍多的"
     f" YOLOv8s（mAP@0.5={fmt(v8s['map50'])}）。这一反直觉的结果表明，在中小规模数据集与跨场景分布偏移条件下，"
     "模型容量并非越大越好：更大的容量更容易过拟合训练场景的特异性纹理，在多数类上略有增益的同时"
     "损害了少数类的泛化能力。工程实践中应优先保证数据规模与质量，再考虑模型容量的提升；"
     "同时 YOLOv8n 仅需约 " + f"{v8n['speed']['inference']:.1f}" +
     " 毫秒的单帧推理时间，具备在车载嵌入式平台实时运行的潜力。")
body("（3）将 CLAHE 增强与暗通道先验去雾以两种方式与检测器融合后发现：融入训练管线时两者使 mAP@0.5 "
     f"分别提升至 {fmt(pipe['clahe_train']['map50'])} 与 {fmt(pipe['dcp_train']['map50'])}（基线 "
     f"{fmt(v8n['map50'])}），且提升幅度几乎一致，而 CLAHE 耗时仅为去雾的 1/37，是性价比最优的方案；"
     "仅在推理端串联则因训练-测试分布偏移反而降低精度（去雾时 mAP@0.5 降至 "
     f"{fmt(pipe['dcp']['map50'])}）。“先增强再检测”的收益必须与训练管线同源兑现。")
body("（4）雾天车辆检测的核心难点在于占比 " + str(pct_small) + "% 的小目标与类别不均衡。"
     "实验中召回率整体低于精确率、摩托车类 mAP@0.5 不足 0.25、少数类别在大模型上性能进一步下降的现象表明，"
     "数据层面的缺陷难以单纯依靠模型容量弥补，后续工作应从分辨率提升、小目标专用检测尺度、"
     "少数类别样本扩充与重加权等方向综合改进。")
body("本文的不足之处在于：测试集规模较小且来源单一，性能估计存在一定方差；数据清洗依赖文件名语义与"
     "规则规则，未能对残留的跨天气噪声进行自动识别；受课程周期限制，未开展去雾预处理与网络结构改进的"
     "对比实验。上述问题将作为后续研究的切入点。")
page_break()

# ================================================================== 参考文献
h1("参考文献")
refs = [
    "Redmon J, Divvala S, Girshick R, et al. You Only Look Once: Unified, Real-Time Object Detection[C]//"
    "Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Las Vegas: IEEE, 2016: 779-788.",
    "Jocher G, Chaurasia A, Qiu J. Ultralytics YOLOv8[CP/OL]. (2023-01-10). https://github.com/ultralytics/ultralytics.",
    "He K, Zhang X, Ren S, et al. Deep Residual Learning for Image Recognition[C]//Proceedings of the IEEE Conference "
    "on Computer Vision and Pattern Recognition (CVPR). Las Vegas: IEEE, 2016: 770-778.",
    "Lin T Y, Dollár P, Girshick R, et al. Feature Pyramid Networks for Object Detection[C]//Proceedings of the IEEE "
    "Conference on Computer Vision and Pattern Recognition (CVPR). Honolulu: IEEE, 2017: 936-944.",
    "Lin T Y, Goyal P, Girshick R, et al. Focal Loss for Dense Object Detection[C]//Proceedings of the IEEE International "
    "Conference on Computer Vision (ICCV). Venice: IEEE, 2017: 2980-2988.",
    "Narasimhan S G, Nayar S K. Vision and the atmosphere[J]. International Journal of Computer Vision, 2002, 48(3): 233-254.",
    "He K, Sun J, Tang X. Single image haze removal using dark channel prior[J]. IEEE Transactions on Pattern Analysis "
    "and Machine Intelligence, 2011, 33(12): 2341-2353.",
    "Zhu Q, Mai J, Shao L. A fast single image haze removal algorithm using color attenuation prior[J]. IEEE Transactions "
    "on Image Processing, 2015, 24(11): 3522-3533.",
    "Li B, Ren W, Fu D, et al. Benchmarking single-image dehazing and beyond[J]. IEEE Transactions on Image Processing, "
    "2018, 28(1): 492-505.",
    "Girshick R, Donahue J, Darrell T, et al. Rich feature hierarchies for accurate object detection and semantic "
    "segmentation[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). "
    "Columbus: IEEE, 2014: 580-587.",
    "Ren S, He K, Girshick R, et al. Faster R-CNN: Towards real-time object detection with region proposal networks"
    "[J]. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2017, 39(6): 1137-1149.",
    "Liu W, Anguelov D, Erhan D, et al. SSD: Single shot multibox detector[C]//Proceedings of the European Conference "
    "on Computer Vision (ECCV). Amsterdam: Springer, 2016: 21-37.",
    "刘书刚, 张林坤, 杜昊东, 等. 雾天条件下改进YOLOv4的目标检测[J]. 系统仿真学报, 2023, 35(8).",
    "谷芳, 朱凯. YOLO-FOG雾天目标检测算法[J]. 装备机械, 2024(2).",
    "郭俊, 邵梦真, 陈昕羽, 等. 基于YOLOv8改进的雾天环境下车辆检测[J]. 软件工程, 2024(12).",
]
for i, r in enumerate(refs, 1):
    para(f"[{i}] {r}", size=10.5, indent=False, line=1.25)
page_break()

# ================================================================== 致谢
h1("致　　谢")
body("本文的完成得益于《数字图像处理》课程的学习与任课教师的悉心指导。从图像退化机理、滤波与形态学等"
     "经典内容，到深度学习时代的目标检测技术，课程构建了从理论到实践的完整知识链条，使笔者得以在本课题中"
     "将课堂所学的成像模型与特征分析方法应用到真实数据问题上。感谢教师在大作业选题与规范写作方面给出的建议，"
     "也感谢 Roboflow Universe 社区贡献者提供的公开数据集。由于笔者水平有限，文中难免存在疏漏与不足，"
     "恳请老师批评指正。")

out = os.path.join(ROOT, "reports", "数字图像处理大作业论文.docx")
doc.save(out)
print("saved:", out)
