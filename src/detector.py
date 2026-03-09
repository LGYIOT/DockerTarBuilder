"""Model loading and prediction logic."""

from pathlib import Path
from typing import Tuple

import cv2
from ultralytics import YOLO

from .config import DEFAULT_CONFIDENCE, DEFAULT_IOU, DEFAULT_IMG_SIZE, OUTPUT_DIR
from .counter import count_detections


class SheepDetector:
    """Detect sheep and count them in images using a trained YOLOv8 model."""

    def __init__(self, model_path: Path | str):
        self.model_path = str(model_path)
        self.model = YOLO(self.model_path)

    def predict(
        self,
        image_path: Path | str,
        conf: float = DEFAULT_CONFIDENCE,
        iou: float = DEFAULT_IOU,
        imgsz: int = DEFAULT_IMG_SIZE,
    ) -> Tuple[int, str]:
        """Run detection and save an annotated image.

        Args:
            image_path: Path to input image.
            conf: Confidence threshold.
            iou: IoU threshold for NMS.
            imgsz: Inference image size.

        Returns:
            Tuple of (detected_count, output_image_path).
        """
        image_path = Path(image_path)
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        results = self.model.predict(source=str(image_path), conf=conf, iou=iou, imgsz=imgsz, verbose=False)
        result = results[0]

        count = count_detections(result)
        annotated = result.plot()
        text = f"Sheep Count: {count}"
        cv2.putText(
            annotated,
            text,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )

        output_path = OUTPUT_DIR / f"{image_path.stem}_detected.jpg"
        cv2.imwrite(str(output_path), annotated)

        return count, str(output_path)
