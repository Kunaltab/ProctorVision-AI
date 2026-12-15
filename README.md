# AI-Based Online Exam Proctoring System

A local exam portal with a timed quiz and a webcam-based proctoring demonstration. The Flask server processes frames from the computer's camera and displays the annotated stream in the quiz. Activity is saved locally for review.

## Features

- Account registration and login with hashed passwords
- Timed multiple-choice quiz
- Face count, blink, gaze, mouth and head-pose estimates
- Object detection using YOLOv3-tiny and OpenCV
- Local activity log and summary page
- Optional standalone microphone experiment in `audio_detection.py`

These estimates can be inaccurate. Activity should be reviewed by a person and should not be treated as proof of misconduct.

## Models Used

| Model / technique | Purpose | Implementation |
| --- | --- | --- |
| **YOLOv3-tiny (pretrained object detection model)** | Detects objects visible in webcam frames using COCO class labels. | OpenCV DNN loads `object_detection_model/config/yolov3-tiny.cfg` and `object_detection_model/weights/yolov3-tiny.weights`; labels come from `object_detection_model/objectLabels/coco.names`. |
| **dlib HOG-based frontal face detector** | Locates and counts faces in each frame. | `dlib.get_frontal_face_detector()` in `facial_detections.py`. |
| **dlib 68-point facial landmark predictor (pretrained shape predictor)** | Finds facial landmark points used for eye tracking, blink estimation, mouth movement, and head pose estimation. | `shape_predictor_68_face_landmarks.dat`, downloaded by `scripts/download_landmarks.py` and loaded through `model_paths.py`. |

**Additional computer vision techniques:** Eye gaze uses landmark-guided eye regions and adaptive thresholding; blinking and mouth opening use geometric landmark-distance ratios/thresholds; head pose uses OpenCV `solvePnP` with facial landmarks. These are rule-based calculations, **not separate trained machine-learning models**.

The YOLO files are included in the repository. The large dlib landmark model is downloaded during setup and is not committed. Check the model/data usage terms described in the setup section before reuse.

## Requirements

- Python 3.11 or 3.12 recommended
- A webcam and camera permission
- Internet access for the initial landmark model download
- A C++ build toolchain if a compatible dlib wheel is unavailable

## Setup

From the project root, create and activate a virtual environment.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/download_landmarks.py
python scripts/check_setup.py
python server.py
```

**Windows PowerShell**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/download_landmarks.py
python scripts/check_setup.py
python server.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000), create an account, sign in and start the quiz. Grant camera permission to the terminal or application running Python. The camera is attached to the server computer, so this setup is intended for a local demonstration.

The download script places `shape_predictor_68_face_landmarks.dat` in `shape_predictor_model/`. The model is excluded from Git because of its size and usage terms. Dlib notes that the iBUG 300-W dataset excludes commercial use. Review the [dlib example and licensing note](https://dlib.net/face_landmark_detection_ex.cpp.html) before using it. The YOLOv3-tiny weights and configuration are included under `object_detection_model/`.

If dlib fails to install, install CMake and your platform's C++ compiler, then retry the dependency installation. The setup checker verifies file and package presence. It does not test camera access or validate model contents.

## Database

SQLite is used by default. The application creates `backend/local_quizo.db` locally. The database and activity log are ignored by Git.

To use MySQL, run `backend/database.sql` on your MySQL server, then set these environment variables before starting the app.

```bash
export DB_BACKEND=mysql
export MYSQL_HOST=localhost
export MYSQL_PORT=3306
export MYSQL_USER=your_user
export MYSQL_PASSWORD=your_password
export MYSQL_DATABASE=quizo
python server.py
```

For an existing MySQL installation, make sure the `sign_up.password` column is at least `VARCHAR(255)` to store hashes. Legacy plaintext accounts are upgraded on successful login. Keep credentials out of Git.

## Optional audio experiment

Install `python -m pip install -r requirements-audio.txt`. PyAudio may require the PortAudio development package on your operating system. Run the experiment with `python -c "from audio_detection import audio_detection; audio_detection()"` and press Ctrl+C to stop. It is separate from the web quiz.

## Project structure

```text
├── server.py                  Flask routes
├── main.py                    Web camera processing and logging
├── app.py                     Standalone desktop demonstration
├── temp.py                    Desktop feature experiment
├── *_detection.py             Detection modules
├── eye_tracker.py             Gaze estimation
├── head_pose_estimation.py    Head-pose estimation
├── mouth_tracking.py          Mouth tracking
├── backend/                   Database helpers and MySQL schema
├── object_detection_model/    YOLO configuration, labels and weights
├── shape_predictor_model/     Landmark model download destination
├── scripts/                   Model download utility
├── static/                    CSS, JavaScript and images
├── templates/                 Flask HTML templates
└── tests/                     Automated database tests
```

Run tests with `python -m unittest discover -s tests`.

GitHub Actions also checks Python and JavaScript syntax and runs the database tests. Camera processing requires a local webcam and downloaded landmark model and is not covered by those automated checks.

## Privacy and limitations

The server writes the most recent session's activity to `activity.txt`. Delete local logs and databases when they are no longer needed. Obtain consent before using a camera or microphone. The summary is shared across the local application and the project lacks production-grade access controls, consent management and deployment hardening. Do not expose this demo publicly or use it for high-stakes decisions without further development and review.
