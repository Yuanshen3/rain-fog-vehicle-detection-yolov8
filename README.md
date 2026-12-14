# 基于 YOLOv8 的雾天道路车辆目标检测（数字图像处理大作业）

> 本项目用于研究雨雾天气条件下的道路车辆目标检测，比较 YOLOv8 基线与 CLAHE、DCP 预处理方案。

## 演示（摄像头 / 视频 / 图片）
```bash
cd bigwork
.venv\Scripts\python.exe scripts\demo.py --source 0                 # 摄像头实时
.venv\Scripts\python.exe scripts\demo.py --source 视频.mp4 --save   # 视频文件
.venv\Scripts\python.exe scripts\demo.py --source 图片.jpg          # 单张图片
.venv\Scripts\python.exe scripts\demo.py --source 图片文件夹         # 批量
# 结果保存到 output\；ESC/Q 退出；--noshow 不弹窗
```

## 目录结构
```
bigwork/
├── scripts/                  # 数据处理、训练、评估和可视化脚本
├── figures/                  # 不含个人信息的实验图表
├── README.md
└── .gitignore
```

数据集、模型权重、训练运行目录、日志和课程论文不随代码仓库发布；可按项目说明在本地准备后复现实验。

## 环境
- Python 3.13
- PyTorch 2.6.0（CUDA 12.4）
- Ultralytics 8.4.204
- NVIDIA GPU（建议显存 8GB 或以上）

## 复现
```bash
.venv/Scripts/python.exe scripts/build_dataset.py     # 建数据集（依赖 Pillow）
.venv/Scripts/python.exe scripts/train.py --model yolov8n --epochs 100 --batch 32
.venv/Scripts/python.exe scripts/train.py --model yolov8s --epochs 100 --batch 32
.venv/Scripts/python.exe scripts/evaluate.py          # 测试集评测+图
python scripts/gen_report.py                         # 可选：生成实验报告
```

## 数据处理要点
- foggy.v1i 实为混合天气集：保留视频帧(891)+foggy/haze/mist(278)，剔除 sand/snow/rain/dusttornado(704)
- Object Detect 的 Fog/Night/Rain/snow/sand/Fresh 是 640×640 整图伪标签，用作雾天筛选条件后剔除
- 类别统一为 car/bus/truck/motorcycle（两数据集标注范围交集，避免系统性漏标）
- 去重：MD5 精确 + dHash 感知(汉明距离≤4，组内)
- 划分：视频按源整段划分（val=GOPR0479，test=GOPR0480），其余按前缀分组 8:1:1

## 关键结果（测试集 117 幅）
| 模型 | P | R | mAP50 | mAP50-95 | 参数量 | 推理 |
|---|---|---|---|---|---|---|
| YOLOv8n | 0.590 | 0.552 | **0.484** | **0.299** | 3.1M | 3.2ms |
| YOLOv8s | 0.606 | 0.478 | 0.479 | 0.286 | 11.1M | 6.6ms |

核心发现：小数据集+跨场景偏移下，轻量模型反超大模型；65.4% 目标短边<32px 是召回率瓶颈。

## 预处理 × 检测融合实验（数字图像处理核心章节）
```bash
.venv/Scripts/python.exe scripts/preprocess.py all        # 生成 CLAHE / DCP 两套数据集
.venv/Scripts/python.exe scripts/train.py --model yolov8n --data fog_vehicle_clahe --epochs 100 --batch 32
.venv/Scripts/python.exe scripts/train.py --model yolov8n --data fog_vehicle_dcp   --epochs 100 --batch 32
.venv/Scripts/python.exe scripts/pipeline_compare.py      # 推理端串联对比 + 图
.venv/Scripts/python.exe scripts/chart_preprocess.py      # 五配置综合图
```
结论：训练端融合 CLAHE 0.543 / DCP 0.542（基线 0.484，+5.9pp）；推理端串联反而降分（分布偏移）。
演示：`python scripts/demo.py --source 0 --preprocess side`（原图|CLAHE|DCP 三路并排）
