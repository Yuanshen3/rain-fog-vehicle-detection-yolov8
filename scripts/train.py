# -*- coding: utf-8 -*-
"""训练 YOLOv8 雾天车辆检测模型。

用法:
    python scripts/train.py --model yolov8n
    python scripts/train.py --model yolov8s
"""
import argparse, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default='yolov8n', choices=['yolov8n', 'yolov8s'])
    ap.add_argument('--data', default='fog_vehicle',
                    help="数据集目录名（data/ 之下），如 fog_vehicle / fog_vehicle_clahe / fog_vehicle_dcp")
    ap.add_argument('--epochs', type=int, default=100)
    ap.add_argument('--batch', type=int, default=16)
    ap.add_argument('--imgsz', type=int, default=640)
    ap.add_argument('--device', default='0')
    args = ap.parse_args()

    from ultralytics import YOLO
    weights = os.path.join(ROOT, 'weights', args.model + '.pt')
    data = os.path.join(ROOT, 'data', args.data, 'data.yaml')

    model = YOLO(weights)
    model.train(
        data=data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=4,
        seed=42,
        patience=30,
        project=os.path.join(ROOT, 'runs'),
        name=args.model + '_' + args.data.replace('fog_vehicle', 'fog'),
        exist_ok=True,
        verbose=True,
        # 数据增强保持 YOLOv8 默认（Mosaic/HFlip/HSV），雾天场景色彩抖动有益
    )
    print('DONE', args.model, args.data, time.strftime('%H:%M:%S'))


if __name__ == '__main__':
    main()
