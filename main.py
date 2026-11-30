import cv2
import mediapipe as mp
import math

import numpy as np

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

with mp_pose.Pose(
        min_detection_confidence=0.3,
        min_tracking_confidence=0.3) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("Ошибка Камеры")
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)

        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            x1 = landmarks[29].x
            x2 = landmarks[30].x
            y1 = landmarks[29].y
            y2 = landmarks[30].y
            dist = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            if (abs(landmarks[29].y - landmarks[25].y) < 0.1 and abs(landmarks[30].y - landmarks[26].y) < 0.1) or (abs(landmarks[29].y - landmarks[23].y) < 0.1 and abs(landmarks[30].y - landmarks[24].y) < 0.1) and landmarks[12].y < 0.5:
                text = "jump"
            elif landmarks[12].y > 0.5:
                text = "sit"
            elif landmarks[12].z * landmarks[11].z < 0:
                if dist > 0.1:
                    text = "going "
                else:
                    text = "idle "
                if landmarks[12].z > 0:
                    text += "right"
                else:
                    text += "left"
            elif landmarks[15].y < landmarks[0].y and landmarks[16].y < landmarks[0].y:
                text = "king"
            else:
                text = "idle"

            mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                connection_drawing_spec=mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
            )

        image = cv2.flip(image, 1)
        if results.pose_landmarks:
            cv2.putText(image, text, (0, 300), cv2.FONT_HERSHEY_SIMPLEX, 5, (0, 255, 255), 3)
        cv2.imshow('Определение позы', image)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            break
