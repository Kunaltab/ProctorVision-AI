"""Check local prerequisites without opening a camera or modifying files."""
from importlib.util import find_spec
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("flask", "werkzeug", "numpy", "cv2", "dlib", "imutils")
ASSETS = (
    "shape_predictor_model/shape_predictor_68_face_landmarks.dat",
    "object_detection_model/config/yolov3-tiny.cfg",
    "object_detection_model/weights/yolov3-tiny.weights",
    "object_detection_model/objectLabels/coco.names",
)


def main():
    missing = False
    print(f"Python {sys.version.split()[0]}")
    for module in MODULES:
        present = find_spec(module) is not None
        print(f"{'OK' if present else 'MISSING'} package {module}")
        missing |= not present
    for asset in ASSETS:
        path = ROOT / asset
        present = path.is_file() and path.stat().st_size > 0
        print(f"{'OK' if present else 'MISSING'} {asset}")
        missing |= not present
    if missing:
        print("Install requirements and run python scripts/download_landmarks.py.")
        return 1
    print("Prerequisites found. Start the app with python server.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
