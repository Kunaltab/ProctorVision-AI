"""Project-relative model paths and a shared facial landmark predictor."""
from functools import lru_cache
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
LANDMARK_MODEL = PROJECT_ROOT / "shape_predictor_model" / "shape_predictor_68_face_landmarks.dat"
YOLO_CONFIG = PROJECT_ROOT / "object_detection_model" / "config" / "yolov3-tiny.cfg"
YOLO_WEIGHTS = PROJECT_ROOT / "object_detection_model" / "weights" / "yolov3-tiny.weights"
YOLO_LABELS = PROJECT_ROOT / "object_detection_model" / "objectLabels" / "coco.names"


@lru_cache(maxsize=1)
def get_landmark_predictor():
    import dlib

    if not LANDMARK_MODEL.is_file():
        raise FileNotFoundError("Missing landmark model. Run: python scripts/download_landmarks.py")
    return dlib.shape_predictor(str(LANDMARK_MODEL))
