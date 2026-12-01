import cv2
import mediapipe as mp
import math
import time
import numpy as np

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
WIDTH, HEIGHT = (1152, 864)
x, y = WIDTH // 2, HEIGHT // 2
pers_x, pers_y = 50, 100
wall_squares = [((200,200,200), 10, HEIGHT - 200, WIDTH - 10, HEIGHT - 100), ((150,150,150), 30, HEIGHT - 500, 230, HEIGHT - 450), ((150,150,150), WIDTH - 230, HEIGHT - 400, WIDTH - 30, HEIGHT - 350), ((150,150,150), WIDTH // 2 - 165, HEIGHT - 450, WIDTH // 2 + 165, HEIGHT - 400)]
jump_speed = 5
move_speed = 5
jump_height = 250
cur_jump_height = 0
is_jumping = False
can_jump = False
text = 'None'

last_save = time.time()
last_landmarks = {}
with mp_pose.Pose(
        min_detection_confidence=0.3,
        min_tracking_confidence=0.3,
        model_complexity=0) as pose:
    while cap.isOpened():
        game_view = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
        ret, frame = cap.read()
        if not ret:
            print("Ошибка Камеры")
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = cv2.flip(image, 1)
        image.flags.writeable = False
        results = pose.process(image)

        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        #позы
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            if time.time() - last_save >= 0.35:
                last_landmarks = landmarks
                last_save = time.time()
            x1 = landmarks[29].x
            x2 = landmarks[30].x
            y1 = landmarks[29].y
            y2 = landmarks[30].y
            dist = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            jumpY = 0.05
            if (last_landmarks != {} and landmarks[31].y - last_landmarks[31].y >= jumpY) and (landmarks[32].y - last_landmarks[32].y >= jumpY):
                text = "jump"
            elif (abs(landmarks[29].y - landmarks[25].y) < 0.1 and abs(landmarks[30].y - landmarks[26].y) < 0.1) or (abs(landmarks[29].y - landmarks[23].y) < 0.1 and abs(landmarks[30].y - landmarks[24].y) < 0.1) and landmarks[12].y < 0.4 and landmarks[13].y < 0.4:
                text = "jump"
            elif landmarks[12].y > 0.4:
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
            cv2.putText(image, text, (0, 300), cv2.FONT_HERSHEY_SIMPLEX, 5, (0, 255, 255), 3)

        #отрисовка персов
        cv2.rectangle(game_view, (x, y), (x + pers_x, y + pers_y), (0,0,255), -1)
        for wall in wall_squares:
            cv2.rectangle(game_view, (wall[1], wall[2]), (wall[3], wall[4]), wall[0], -1)
        if game_view[y + pers_y + jump_speed][x].all() == 0 and not is_jumping:
            y += jump_speed
            can_jump = False
        elif game_view[y + pers_y + 1][x].all() == 0 and not is_jumping:
            y += 1
            can_jump = False
        else:
            can_jump = True

        if is_jumping:
            y -= jump_speed
            cur_jump_height += jump_speed
            if cur_jump_height >= jump_height:
                is_jumping = False

        if text == "going left":
            x -= move_speed
        elif text == "going right":
            x += move_speed
        elif text == "jump" and not is_jumping and can_jump:
            is_jumping = True
            can_jump = False
            cur_jump_height = 0

        cv2.imshow('Игр', game_view)
        cv2.imshow('Определение позы', image)
        if cv2.waitKey(10) and 1 == 0:
            break
