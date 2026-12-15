import cv2
import imutils
import time
from facial_detections import detectFace
from blink_detection import isBlinking
from mouth_tracking import mouthTrack
from object_detection import detectObject
from eye_tracker import gazeDetection
from head_pose_estimation import head_pose_detection 
import os
from datetime import datetime

try:
    import winsound
except ImportError:
    winsound = None

global data_record
data_record = []

#For Beeping
frequency = 2500
duration = 1000


def beep():
    if winsound:
        winsound.Beep(frequency, duration)
    else:
        print("\a", end="")

cam = None

#Face Count If-else conditions
def faceCount_detection(faceCount):
    if faceCount > 1:
        time.sleep(5)
        remark = "Multiple faces has been detected."
        beep()
    elif faceCount == 0:
        remark = "No face has been detected."
        time.sleep(3)
        beep()
    else:
        remark = "Face detecting properly."
    return remark


#Main function 
def proctoringAlgo():

    blinkCount = 0

    while True:
        ret, frame = cam.read()
        if not ret or frame is None:
            break
        # frame = imutils.resize(frame, width=450)

        record = []

        #Reading the Current time
        current_time = datetime.now().strftime("%H:%M:%S.%f")
        print("Current Time is:", current_time)
        record.append(current_time)

        #Returns the face count and will detect the face.
        faceCount, faces = detectFace(frame)
        remark = faceCount_detection(faceCount)
        print(remark)
        record.append(remark)
        # print(faceCount)

        if faceCount == 1:

            #Blink Detection
            blinkStatus = isBlinking(faces, frame)
            print(blinkStatus[2])

            if blinkStatus[2] == "Blink":
                blinkCount += 1
                record.append(blinkStatus[2] + " count: " + str(blinkCount))
            else:
                record.append(blinkStatus[2])


            # Gaze Detection
            eyeStatus = (gazeDetection(faces, frame))
            print(eyeStatus)
            record.append(eyeStatus)

            #Mouth Position Detection
            mouth_status = mouthTrack(faces, frame)
            print(mouth_status)
            record.append(mouth_status)

            #Object detection using YOLO
            objectName = detectObject(frame)
            print(objectName)
            record.append(objectName)

            if len(objectName) > 1:
                time.sleep(4)
                beep()
                continue

            # Head Pose estimation
            head_status = head_pose_detection(faces, frame)
            print(head_status)
            record.append(head_status)
        
        else:
            data_record.append(record)
            continue

        data_record.append(record)
        # eyeStatus = gazeDetection(faces, frame)
        # print(eyeStatus)
        # print(objectName) 

        cv2.imshow('Frame', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cam.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        raise SystemExit('Camera unavailable. Check camera permissions.')
    proctoringAlgo()

    # Convert the list to a string with each element on a new line
    activityVal = "\n".join(map(str, data_record))
    # print(activityVal)

    with open('activity.txt', 'w') as file:
        file.write(str(activityVal))
