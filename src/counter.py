"""Counting utility for detection results."""

from typing import Any


def count_detections(result: Any) -> int:
    """Count detections from a single Ultralytics result object.

    Args:
        result: An item from YOLO model inference results.

    Returns:
        Number of detected objects.
    """
    if not hasattr(result, "boxes") or result.boxes is None:
        return 0
    return len(result.boxes)
