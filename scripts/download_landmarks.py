"""Download the dlib 68-point landmark model for local use."""
import bz2
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen

URL = "https://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"
DESTINATION = Path(__file__).resolve().parents[1] / "shape_predictor_model" / "shape_predictor_68_face_landmarks.dat"


def main():
    if DESTINATION.exists():
        print(f"Already present: {DESTINATION}")
        return
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    print("Downloading the dlib landmark model. Review the iBUG 300-W usage terms before use.")
    with tempfile.TemporaryDirectory(dir=DESTINATION.parent) as directory:
        archive = Path(directory) / "model.bz2"
        model = Path(directory) / "model.dat"
        with urlopen(URL, timeout=120) as response, archive.open("wb") as output:
            shutil.copyfileobj(response, output)
        with bz2.open(archive, "rb") as source, model.open("wb") as output:
            shutil.copyfileobj(source, output)
        model.replace(DESTINATION)
    print(f"Saved: {DESTINATION}")


if __name__ == "__main__":
    main()
