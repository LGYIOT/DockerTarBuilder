"""Project configuration constants."""

from pathlib import Path

# Root paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_CONFIG = PROJECT_ROOT / "datasets" / "sheep" / "data.yaml"
DEFAULT_WEIGHTS = PROJECT_ROOT / "runs" / "detect" / "train" / "weights" / "best.pt"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

# Default model and runtime settings
DEFAULT_MODEL = "yolov8n.pt"
DEFAULT_IMG_SIZE = 640
DEFAULT_CONFIDENCE = 0.25
DEFAULT_IOU = 0.45
