from __future__ import annotations

import argparse
from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser(description="Train YOLO on dog-breeds-355 dataset")
    parser.add_argument("--data", default="dog-breeds-355/data.yaml", help="Path to data.yaml")
    parser.add_argument("--model", default="yolov8n.pt", help="YOLO model checkpoint")
    parser.add_argument("--epochs", type=int, default=80)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", default="0", help="cuda device id, 'cpu', or '0,1'")
    parser.add_argument("--project", default="runs/detect")
    parser.add_argument("--name", default="dog_breeds_355")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    model = YOLO(args.model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        project=args.project,
        name=args.name,
        workers=args.workers,
        cache=True,
        pretrained=True,
    )


if __name__ == "__main__":
    main()
