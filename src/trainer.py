"""Model training logic for sheep detection."""

from pathlib import Path

from ultralytics import YOLO

from .config import DEFAULT_IMG_SIZE, DEFAULT_MODEL


def train_model(
    data_config: Path | str,
    model_name: str = DEFAULT_MODEL,
    epochs: int = 100,
    imgsz: int = DEFAULT_IMG_SIZE,
    batch: int = 16,
    project: str = "runs/detect",
    name: str = "train",
) -> None:
    """Train YOLOv8 model on sheep dataset.

    Args:
        data_config: Path to YAML dataset config.
        model_name: Base model checkpoint to start from.
        epochs: Number of training epochs.
        imgsz: Input image size.
        batch: Batch size.
        project: Output project directory.
        name: Run name.
    """
    model = YOLO(model_name)
    model.train(
        data=str(data_config),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        project=project,
        name=name,
    )
