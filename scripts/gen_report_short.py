# -*- coding: utf-8 -*-
"""
生成精简版论文（两大部分结构：第一部分 雾天图像预处理 / 第二部分 YOLO 车辆检测）
运行: E:/study/自然语言处理/nlp_lab/.venv/Scripts/python.exe scripts/gen_report_short.py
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

TITLE = "基于图像预处理与YOLOv8的雾天道路车辆目标检测方法研究"
TITLE_EN = "Foggy Road Vehicle Object Detection via Image Preprocessing and YOLOv8"
KEYWORDS = "雾天；图像预处理；暗通道先验；CLAHE；YOLOv8"
KEYWORDS_EN = "foggy weather; image preprocessing; dark channel prior; CLAHE; YOLOv8"
CN = {"car": "轿车", "bus": "客车", "truck": "货车", "motorcycle": "摩托车"}

n_train, n_val, n_test = meta["splits"]["train"], meta["splits"]["val"], meta["splits"]["test"]
n_total = meta["total"]
cb = meta["class_boxes"]["train"]
n_box_train = sum(cb.values())
n_box = n_box_train + sum(meta["class_boxes"]["val"].values()) + sum(meta["class_boxes"]["test"].values())
pct_small = 65.4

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
    para(text, cn="黑体", size=15, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=18, after=12)


def part(text):
    """部分标题（第一部分/第二部分）"""
    para(text, cn="黑体", size=16, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=20, after=14)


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
    "雾天低能见度会显著降低道路图像的对比度与清晰度，使基于视觉的车辆感知变得困难。本文按“图像预处理”与"
    "“目标检测模型”两大部分组织研究工作。第一部分围绕雾天图像的数字图像处理：依据大气散射模型分析退化机理，"
    "实现 CLAHE 自适应直方图均衡与暗通道先验去雾两种预处理算法；同时对两个 Roboflow 公开数据集进行数据治理，"
    "筛选雾天样本、剔除整图形式标注的伪目标框、统一四类车辆标签，经 MD5 与 dHash 双重去重并按视频源分组"
    "划分，构建了 1977 幅图像、10108 个标注框的雾天车辆检测数据集。第二部分基于 YOLOv8 展开检测实验："
    "训练 YOLOv8n 与 YOLOv8s 并对比，再将两种预处理算法以推理端串联与训练端融合两种方式与检测器结合。"
    f"结果表明：轻量的 YOLOv8n（mAP@0.5={fmt(ev['yolov8n']['map50'])}）优于更大的 YOLOv8s；预处理融入训练"
    f"管线时 CLAHE 与去雾使 mAP@0.5 提升至 {fmt(pipe['clahe_train']['map50'])} 与 {fmt(pipe['dcp_train']['map50'])}"
    "（约 +5.9 个百分点），而仅在推理端串联反而因分布偏移降低精度。CLAHE 耗时仅为去雾的 1/37，"
    "是性价比最优的方案。")
para(abs_cn, size=12)
para("", indent=False, size=6)
para("关键词　" + KEYWORDS, size=12, indent=False)
page_break()

# ================================================================== 英文摘要
para(TITLE_EN, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=8)
para("Abstract", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=6)
abs_en = (
    "Foggy weather significantly reduces the contrast and clarity of road images, making vision-based vehicle "
    "perception difficult. This paper is organized in two parts: image preprocessing and object detection model. "
    "Part I addresses digital image processing of foggy images: the degradation mechanism is analyzed under the "
    "atmospheric scattering model, and two preprocessing algorithms, CLAHE and dark channel prior dehazing, are "
    "implemented; meanwhile, two Roboflow public datasets are audited and governed by selecting foggy samples, "
    "removing pseudo full-image boxes, unifying four vehicle categories, MD5/dHash deduplication and video-source-"
    "aware splitting, yielding a dataset of 1977 images with 10108 boxes. Part II conducts detection experiments "
    "with YOLOv8: YOLOv8n and YOLOv8s are trained and compared, and the two preprocessing algorithms are fused "
    "with the detector via inference-side serial connection and training-side integration. Results show that the "
    f"lightweight YOLOv8n (mAP@0.5={fmt(ev['yolov8n']['map50'])}) outperforms the larger YOLOv8s; when integrated "
    f"into the training pipeline, CLAHE and dehazing raise mAP@0.5 to {fmt(pipe['clahe_train']['map50'])} and "
    f"{fmt(pipe['dcp_train']['map50'])} (about +5.9 points), whereas inference-side-only preprocessing degrades "
    "accuracy due to distribution shift. CLAHE costs only 1/37 of the dehazing time and is the most efficient "
    "choice.")
para(abs_en, size=12)
para("", indent=False, size=6)
para("Key words　" + KEYWORDS_EN, size=12, indent=False)
page_break()

# ================================================================== 目录
para("目　　录", cn="黑体", size=16, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=8)
toc_items = [
    ("第1章　绪论", 1),
    ("第一部分　雾天图像预处理", 1),
    ("第2章　雾天图像退化机理与预处理算法", 1),
    ("2.1　大气散射模型", 2), ("2.2　CLAHE 自适应直方图均衡", 2),
    ("2.3　暗通道先验去雾", 2),
    ("第3章　雾天车辆数据集治理与预处理效果", 1),
    ("3.1　原始数据集体检", 2), ("3.2　清洗、合并与防泄漏划分", 2),
    ("3.3　预处理效果与数据统计", 2),
    ("第二部分　基于YOLOv8的车辆检测", 1),
    ("第4章　YOLOv8 模型与实验设置", 1),
    ("4.1　YOLOv8 网络结构", 2), ("4.2　实验环境与训练策略", 2),
    ("第5章　实验结果与分析", 1),
    ("5.1　预处理与检测器的融合方式对比", 2),
    ("5.2　训练过程与模型规模对比", 2),
    ("5.3　检测效果可视化与改进方向", 2),
    ("结论与展望", 1), ("参考文献", 1), ("致谢", 1),
]
for txt, lv in toc_items:
    p = para(txt, size=12, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
    if lv == 1:
        p.runs[0].font.bold = True
para("（提示：在 Word 中选中本页，用“引用 → 目录 → 自动目录”替换为带页码目录）",
     size=9, indent=False, color=(192, 0, 0))
page_break()

# ================================================================== 第1章 绪论
h1("第1章　绪论")
body("随着智能交通与辅助驾驶技术的发展，车载视觉感知已成为自动驾驶技术栈的重要一环。然而在雾、霾等低能见度"
     "天气中，大气颗粒物对光线的强散射作用使道路图像出现对比度下降、色彩偏移与边缘模糊等退化，远距离车辆往往"
     "只剩模糊剪影，检测器极易漏检误检。雾天车辆检测的难点可归纳为三方面：一是成像退化随场景深度呈指数增强；"
     "二是车载视角下车辆目标普遍偏小，本文所用数据集中约 " + str(pct_small) + "% 的标注框短边不足 32 像素；"
     "三是公开雾天标注数据稀缺且多源异构，直接混用会引入系统性标注噪声。")
body("针对上述问题，本文按“图像预处理”与“目标检测模型”两大部分组织研究。第一部分（第2、3章）聚焦数字图像"
     "处理：从大气散射模型出发理解雾天退化机理，实现 CLAHE 增强与暗通道先验去雾两种经典算法，并完成多源"
     "雾天数据集的治理与构建；第二部分（第4、5章）聚焦基于 YOLOv8 的检测实验：训练不同规模的模型，"
     "并将第一部分的预处理算法以推理端串联与训练端融合两种方式与检测器结合，系统对比其收益差异。"
     "两部分以“预处理如何服务于检测”为主线衔接，实验表明预处理的价值必须与训练管线同源兑现。")
page_break()

# ================================================================== 第一部分
part("第一部分　雾天图像预处理")
h1("第2章　雾天图像退化机理与预处理算法")
h2("2.1　大气散射模型")
body("雾天成像最常用的描述是大气散射模型。Narasimhan 与 Nayar[6] 将雾天图像 I(x) 表示为场景辐射衰减项与"
     "大气光叠加项之和：")
para("I(x) = J(x)·t(x) + A·(1 − t(x))，其中 t(x) = e^(−βd(x))", size=12,
     align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
body("式中 J(x) 为无雾场景辐射，A 为大气光，t(x) 为透射率，β 为散射系数，d(x) 为场景深度。透射率随深度"
     "指数衰减，意味着越远的目标被衰减和淹没得越严重，同一幅图像中近处车辆清晰、远处车辆模糊，目标特征呈现"
     "显著的尺度与退化双梯度分布。预处理算法的目标即从 I(x) 估计并剥离 A 与 t(x) 的影响，或在不依赖物理"
     "估计的前提下提升图像的对比度与可分性，本文分别沿这两条路线实现暗通道先验去雾与 CLAHE 增强。")
h2("2.2　CLAHE 自适应直方图均衡")
body("全局直方图均衡对整幅图像使用同一映射曲线，在雾天图像中容易过度放大天空等大面积区域的对比度并淹没"
     "局部细节。CLAHE（限制对比度自适应直方图均衡）将图像划分为 8×8 子块，对各子块独立统计直方图，"
     "并将超出裁剪限幅（clipLimit=2.0）的直方图质量重新均匀分配，从而在增强局部对比度的同时抑制噪声放大。"
     "考虑到色彩通道间的相关性，本文将图像转换至 LAB 色彩空间，仅对亮度通道 L 执行 CLAHE，避免色度失真。"
     "该算法无物理参数依赖，单图耗时仅约 5 毫秒。")
h2("2.3　暗通道先验去雾")
body("He 等[7]通过对数千幅户外无雾图像的统计发现：无雾图像局部区域内至少存在一个颜色通道取值极低，"
     "该最小值构成暗通道。对大气散射模型两侧取暗通道并近似无雾块暗通道为零，可得透射率粗估计 "
     "t(x) = 1 − ω·min(I/A)，其中 ω=0.95 为保留少量雾感以维持深度知觉的去雾强度系数；大气光 A 取暗通道"
     "最亮的前 0.1% 像素在原图中的均值。粗透射率存在块效应，本文以 40 像素半径的导向滤波细化边缘，"
     "恢复时透射率下限取 0.1 以抑制噪声放大：J(x) = (I(x) − A)/max(t(x), 0.1) + A。全数据集统计的平均"
     "透射率介于 0.42~0.46，证实雾浓度普遍较高；去雾单图耗时约 185 毫秒，且在天空区域存在固有伪影"
     "（暗通道假设在天空不成立），这是其与 CLAHE 对比时的主要短板。两种算法的路线与特性对比见表 2-1。")
add_table(["对比项", "CLAHE 对比度增强", "暗通道先验去雾"],
          [["技术路线", "非物理：局部对比度增强", "物理：估计透射率反演去雾"],
           ["关键参数", "clipLimit=2.0，8×8 子块", "ω=0.95，导向滤波 r=40，t₀=0.1"],
           ["单图耗时", "约 5 ms", "约 185 ms"],
           ["主要优点", "快速、观感自然、无色度失真", "可恢复远处目标轮廓、物理可解释"],
           ["主要局限", "不突破雾造成的对比度上限", "天空伪影、耗时约为前者 37 倍"]],
          cap="表 2-1　两种预处理算法特性对比")
page_break()

h1("第3章　雾天车辆数据集治理与预处理效果")
h2("3.1　原始数据集体检")
body("预处理与检测都需要高质量的雾天数据，而公开数据集并不直接可用。本文选用两个 Roboflow Universe 数据集："
     " foggy 数据集共 1873 幅、标注四类车辆，名为 foggy 实为混合天气集——891 幅行车记录仪视频帧为真实雾天"
     "（抽样目视确认），其余 982 幅按文件名分为 foggy、haze、mist、sand_storm、snow_storm、rain_storm 等，"
     "非雾样本占 52.4%；Object Detect 数据集共 6000 幅、23 类，存在类别冗余（Road light 与 RoadLight 并存、"
     " objects 仅 1 次），且 Fog、Night、Rain、snow、sand、Fresh 六个类别的标注框面积中位数均为 640×640，"
     "即整幅图像大小，本质是被“画”成目标框的图像级场景标签，若参与训练将严重干扰真实目标的学习。")
h2("3.2　清洗、合并与防泄漏划分")
body("数据治理按四步进行：第一步筛选雾天样本，foggy 数据集保留 12 段视频帧及 foggy、haze、mist 开头的"
     " 278 幅，剔除沙尘、雨、雪、尘卷风共 704 幅；Object Detect 数据集以 Fog 场景标签为筛选条件保留 944 幅。"
     "第二步剔除伪框并统一类别，考虑 foggy 数据集仅标注车辆，保留行人等类别将在 1169 幅图上形成系统性漏标，"
     "故取两数据集标注交集，统一为轿车、客车、货车、摩托车四类。第三步去重，MD5 精确去重移除 0 幅，"
     " dHash 感知哈希（同组内汉明距离≤4）移除 13 幅近似重复帧。第四步防泄漏划分，12 段视频整段划分"
     "（10 段入训练集，GOPR0479 入验证集，GOPR0480 入测试集），确保测试场景与训练场景完全不同；"
     "其余图像按文件名前缀分组后以组为单位按 8:1:1 随机划分。")
h2("3.3　预处理效果与数据统计")
body(f"最终数据集共 {n_total} 幅图像、{n_box} 个标注框（训练 {n_train}、验证 {n_val}、测试 {n_test}）。"
     "图 3-1 显示训练集类别严重不均衡：轿车 7368 个实例占 85.4%，摩托车仅 63 个，相差超过 100 倍；"
     "图 3-2 显示 " + str(pct_small) + "% 的框短边小于 32 像素，小目标占绝对多数。图 3-3 给出同一浓雾"
     "路段在两种预处理算法下的视觉效果：CLAHE 在保持自然观感的前提下恢复了车辆与背景的对比度；"
     "去雾后的图像整体偏暗、饱和度显著提升，远处车辆的轮廓得到一定恢复，但天空出现明显的色块伪影，"
     "与 2.3 节的理论分析一致。预处理后的图像将作为第二部分检测实验的输入变体。数据集划分统计见表 3-1。")
_cb = meta["class_boxes"]
add_table(["划分", "图像数", "标注框数", "轿车", "客车", "货车", "摩托车"],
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
          cap="表 3-1　治理后雾天车辆数据集统计")
figure("fig_dataset_stat.png", 14.2, "图 3-1　数据集类别分布与划分比例")
figure("fig_box_size.png", 10.5, "图 3-2　训练集标注框尺寸分布（对数坐标）")
figure("fig_preprocess_effect.png", 15.0, "图 3-3　同一浓雾图像的预处理效果对比（原图 / CLAHE / 暗通道去雾）")
page_break()

# ================================================================== 第二部分
part("第二部分　基于YOLOv8的车辆检测")
h1("第4章　YOLOv8 模型与实验设置")
h2("4.1　YOLOv8 网络结构")
body("现代单阶段检测器由骨干网络、颈部网络与检测头组成。骨干网络以 ResNet[3] 的残差结构为基础提取多层次"
     "特征；FPN[4] 通过自顶向下侧向连接融合多尺度特征，是小目标检测的关键；Focal Loss[5] 缓解了正负样本"
     "不均衡问题。YOLOv8[2] 在此基础上做了多项改进：骨干网络以 C2f 模块取代 C3，引入更密集的跨层分支连接，"
     "保留更丰富的小目标梯度流；颈部采用 PAN-FPN 双向融合，输出 P3/P4/P5 三个尺度特征，其中下采样 8 倍的"
     " P3 尺度专门负责小目标；检测头采用解耦设计并取消锚框，以分布焦点损失（DFL）建模边界框位置分布，"
     "分类分支采用二元交叉熵、回归分支由 CIoU 与 DFL 损失组成，训练时由 TaskAlignedAssigner 依据分类得分"
     "与 IoU 的加权组合动态分配正样本。YOLOv8 提供 n/s/m/l/x 五种规模，本文选用差异最大的 n 与 s 两档"
     "进行容量对比实验。")
h2("4.2　实验环境与训练策略")
body("实验硬件为 NVIDIA GeForce RTX 4070 Laptop GPU（8 GB 显存），软件环境为 Windows 11、Python 3.13、"
     " PyTorch 2.6.0（CUDA 12.4）与 Ultralytics 8.4.204，全程启用混合精度。两种规模模型均加载 COCO 预训练"
     "权重迁移学习，输入分辨率 640×640，训练 100 个 epoch 并配合早停（patience=30），batch size 32，"
     "随机种子 42 保证可复现，优化器由框架自适应选择、学习率余弦退火。数据增强采用默认组合：Mosaic 四图"
     "拼接增加小目标场景多样性，HSV 色彩抖动模拟不同雾浓度，水平翻转保持语义；最后 10 个 epoch 关闭 "
     " Mosaic 以在真实分布上收敛。评价指标以 mAP@0.5 与 mAP@0.5:0.95 为主。")
page_break()

h1("第5章　实验结果与分析")
h2("5.1　预处理与检测器的融合方式对比")
body("本节是两部分工作的交汇点：将第一部分的两种预处理算法分别以推理端串联（原图模型不变，检测前逐图处理）"
     "与训练端融合（训练集整体预处理后重训同规模模型，测试同源）两种方式与 YOLOv8n 结合，五种配置除预处理"
     "外设置完全一致。表 5-1 表明，预处理的价值取决于接入位置：训练端融合时 CLAHE 与去雾分别将 mAP@0.5 提升至 "
     f" {fmt(pipe['clahe_train']['map50'])} 与 {fmt(pipe['dcp_train']['map50'])}（基线 {fmt(ev['yolov8n']['map50'])}，"
     "提升约 5.9 个百分点，mAP@0.5:0.95 相对提升约 15%）——预处理压缩了雾浓度差异带来的动态范围，"
     "等效于面向任务的归一化；推理端串联则精度不升反降，去雾时 mAP@0.5 仅 "
     f"{fmt(pipe['dcp']['map50'])}，原因是预处理后的图像偏离了检测器的训练分布。图 5-2 的定性对比中，"
     "同一密集车流场景原图与 CLAHE 流水线分别检出 50 与 51 个目标，去雾后仅 41 个。两种算法训练端提升几乎"
     "一致，而 CLAHE 耗时仅为去雾的 1/37，工程上推荐 CLAHE 作为训练端预处理方案。")
add_table(["配置", "P", "R", "mAP@0.5", "mAP@0.5:0.95", "预处理(ms/图)"],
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
          cap="表 5-1　预处理与检测器两种融合方式的性能对比")
figure("fig_preprocess_all.png", 14.2, "图 5-1　五种配置的检测性能综合对比")
figure("fig_pipeline_vis.png", 15.0, "图 5-2　同一路段图像在三种推理端串联流水线下的检测结果")
h2("5.2　训练过程与模型规模对比")
v8n, v8s = ev["yolov8n"], ev["yolov8s"]
ep_n, t_n = train_info("yolov8n_fog")
ep_s, t_s = train_info("yolov8s_fog")
body("模型规模方面，YOLOv8n 以 mAP@0.5=" + fmt(v8n['map50']) + "、mAP@0.5:0.95=" + fmt(v8n['map']) +
     " 全面略优于参数量三倍多的 YOLOv8s（mAP@0.5=" + fmt(v8s['map50']) + "），其验证集 mAP 同样更高"
     "（0.634 对 0.602）。这一反直觉结果源于数据规模与模型容量的失配：训练集仅 1700 余幅且多来自十段视频，"
     "容量更大的模型更容易记住训练场景的特异性纹理而非学习泛化特征，在少数类别上退化尤为明显——客车 "
     f" mAP@0.5 从 {fmt(v8n['per_class']['bus']['map50'])} 降至 {fmt(v8s['per_class']['bus']['map50'])}。"
     "工程含义明确：中小规模自建数据集应优先投入数据质量而非模型容量，且 v8n 单帧推理仅约 "
     f"{v8n['speed']['inference']:.1f} 毫秒，具备实时部署潜力。受早停控制，两模型实际训练 "
     + str(ep_n) + " / " + str(ep_s) + f" 个 epoch（约 {t_n:.0f} / {t_s:.0f} 分钟）。")
figure("fig_train_curves_v8n.png", 14.6, "图 5-3　YOLOv8n 训练过程曲线")
figure("fig_class_compare.png", 12.5, "图 5-4　各类别 mAP@0.5 对比")
h2("5.3　检测效果可视化与改进方向")
body("图 5-5 展示基线模型的典型检测结果：中近距车辆可稳定检出且定位准确，被部分遮挡的车辆仍可检出；"
     "浓雾中远距离车辆仅剩模糊轮廓，出现明显漏检，精确率整体高于召回率也印证漏检是主要错误模式。"
     "综合两部分工作，改进方向包括：针对占比 " + str(pct_small) + "% 的小目标提升输入分辨率或引入 P2 "
     "检测尺度；对客车、摩托车过采样或加权；将训练端离线预处理升级为可学习的轻量去雾前端，与检测器端到端"
     "联合训练；扩充多场景测试集以获得更稳健的性能估计。")
figure("fig_detect_vis.png", 14.6, "图 5-5　YOLOv8n 测试集检测效果示例")
page_break()

# ================================================================== 结论
h1("结论与展望")
body("本文按“图像预处理”与“目标检测模型”两大部分完成了雾天车辆检测的完整研究。第一部分实现了 CLAHE 与"
     "暗通道先验去雾两种经典算法，并通过数据体检发现 foggy 数据集非雾样本占 52.4%、Object Detect 数据集存在"
     "六个整图级伪目标类别等问题，提出了“语义筛选+伪框剔除+类别统一+双重去重+按视频源分组划分”的数据治理"
     "范式。第二部分在统一数据集上的实验给出三个结论：其一，轻量的 YOLOv8n（mAP@0.5=" + fmt(v8n['map50']) +
     "）优于 YOLOv8s，小数据集下模型容量并非越大越好；其二，预处理融入训练管线使 mAP@0.5 提升至 "
     f"{fmt(pipe['clahe_train']['map50'])}（CLAHE）与 {fmt(pipe['dcp_train']['map50'])}（去雾），"
     "仅在推理端串联反而降分，“先增强再检测”的收益必须与训练管线同源兑现；其三，占比 " + str(pct_small) +
     "% 的小目标与类别不均衡仍是核心瓶颈。本文的不足在于测试集规模较小、去雾依赖固定参数，"
     "后续将探索可学习去雾前端与检测器的端到端联合优化。")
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
     "本文第一部分的预处理算法与第二部分的检测实验正是这两条脉络的结合。感谢任课教师郝永静老师在大作业"
     "选题与规范写作方面的指导，也感谢 Roboflow Universe 社区贡献者提供的公开数据集。由于笔者水平有限，"
     "文中难免存在疏漏，恳请老师批评指正。")

out = os.path.join(ROOT, "reports", "数字图像处理大作业论文-精简版v2.docx")
doc.save(out)
print("saved:", out)
