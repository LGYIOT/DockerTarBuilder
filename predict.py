"""Inference entry point for sheep detection and counting."""

import argparse

from src.config import DEFAULT_CONFIDENCE, DEFAULT_IMG_SIZE, DEFAULT_IOU, DEFAULT_WEIGHTS
from src.detector import SheepDetector


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Predict sheep count in an image.")
    parser.add_argument("--weights", type=str, default=str(DEFAULT_WEIGHTS), help="Path to trained best.pt")
    parser.add_argument("--image", type=str, required=True, help="Path to input image")
    parser.add_argument("--conf", type=float, default=DEFAULT_CONFIDENCE, help="Confidence threshold")
    parser.add_argument("--iou", type=float, default=DEFAULT_IOU, help="IoU threshold")
    parser.add_argument("--imgsz", type=int, default=DEFAULT_IMG_SIZE, help="Inference image size")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    detector = SheepDetector(args.weights)
    count, output = detector.predict(args.image, conf=args.conf, iou=args.iou, imgsz=args.imgsz)
    print(f"Detected sheep count: {count}")
    print(f"Saved annotated image to: {output}")


if __name__ == "__main__":
    main()
