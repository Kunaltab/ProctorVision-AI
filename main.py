import cv2
import imutils
import numpy as np
import platform
import time
from collections import deque
from pathlib import Path
from threading import Lock
from facial_detections import detectFace
from blink_detection import isBlinking
from mouth_tracking import mouthTrack
from object_detection import detectObject
from eye_tracker import gazeDetection
from head_pose_estimation import head_pose_detection
from datetime import datetime

try:
    import winsound
except ImportError:
    winsound = None


global data_record
data_record = deque(maxlen=10000)

running = True
cam = None
camera_unavailable = False
stream_lock = Lock()


#For Beeping
frequency = 2500
duration = 1000

def beep():
    if winsound:
        winsound.Beep(frequency, duration)
    else:
        print("\a", end="")


def get_camera():
    global cam, camera_unavailable
    if camera_unavailable:
        return None
    if cam is None or not cam.isOpened():
        if platform.system() == "Darwin":
            cam = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
        else:
            cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            camera_unavailable = True
            return None
    return cam


def initialize_camera():
    camera = get_camera()
    return camera is not None and camera.isOpened()

#Face Count If-else conditions
def faceCount_detection(faceCount):
    if faceCount > 1:
        return "Multiple faces detected."
    if faceCount == 0:
        return "No face detected."
    return "Face detected."


#Main function 
def proctoringAlgo():
    global running, cam, camera_unavailable
    if not stream_lock.acquire(blocking=False):
        return
    try:
        running = True
        data_record.clear()
        yield from _proctoring_frames()
    finally:
        running = False
        if cam is not None:
            cam.release()
            cam = None
        camera_unavailable = False
        try:
            main_app()
        finally:
            stream_lock.release()


def _proctoring_frames():
    blinkCount = 0
    while running:
        camera = get_camera()
        ret, frame = camera.read() if camera is not None else (False, None)
        if not ret or frame is None:
            frame = create_error_frame("Camera unavailable")
            _, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            time.sleep(1)
            continue
        # frame = imutils.resize(frame, width=450)

        record = []

        #Reading the current time
        current_time = datetime.now().strftime("%H:%M:%S.%f")
        record.append(current_time)

        #Returns the face count and will detect the face.
        faceCount, faces = detectFace(frame)
        record.append(faceCount_detection(faceCount))
        # print(faceCount)

        if faceCount == 1:

            #Blink Detection
            blinkStatus = isBlinking(faces, frame)

            if blinkStatus[2] == "Blink":
                blinkCount += 1
                record.append(blinkStatus[2] + " count: " + str(blinkCount))
            else:
                record.append(blinkStatus[2])


            # Gaze Detection
            eyeStatus = (gazeDetection(faces, frame))
            record.append(eyeStatus)

            # Mouth Position Detection
            record.append(mouthTrack(faces, frame))
            # mouthTrack(faces, frame)

            # Object detection using YOLO
            objectName = detectObject(frame)
            record.append(objectName)



            # Head Pose estimation
            record.append(head_pose_detection(faces, frame))

        
        data_record.append(record)


        # eyeStatus = gazeDetection(faces, frame)
        # print(eyeStatus)
        # print(objectName) 


        #Convert the frame to JPEG format
        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
    
        yield (b'--frame\r\n'
           b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')




def create_error_frame(message):
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(frame, message, (120, 210), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(frame, "Allow camera access for Terminal/Codex", (70, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    return frame


def stop_proctoring():
    global running, cam, camera_unavailable
    running = False
    # The stream owns and releases the camera in its finally block.
    if stream_lock.acquire(timeout=3):
        try:
            if cam is not None:
                cam.release()
                cam = None
            camera_unavailable = False
            main_app()
        finally:
            stream_lock.release()



def main_app():

    # print(data_record)
    # Convert the list to a string with each element on a new line
    activityVal = "\n".join(map(str, data_record))
    # print(activityVal)

    with Path(__file__).resolve().with_name('activity.txt').open('w', encoding='utf-8') as file:
        file.write(str(activityVal))
