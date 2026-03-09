"""Training entry point for sheep detection."""

import argparse

from src.config import DATA_CONFIG, DEFAULT_IMG_SIZE, DEFAULT_MODEL
from src.trainer import train_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a YOLOv8 sheep detection model.")
    parser.add_argument("--data", type=str, default=str(DATA_CONFIG), help="Path to data.yaml")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="YOLO base model (e.g., yolov8n.pt)")
    parser.add_argument("--epochs", type=int, default=100, help="Training epochs")
    parser.add_argument("--imgsz", type=int, default=DEFAULT_IMG_SIZE, help="Image size")
    parser.add_argument("--batch", type=int, default=16, help="Batch size")
    parser.add_argument("--project", type=str, default="runs/detect", help="Output project dir")
    parser.add_argument("--name", type=str, default="train", help="Run name")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    train_model(
        data_config=args.data,
        model_name=args.model,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        project=args.project,
        name=args.name,
    )


if __name__ == "__main__":
    main()
