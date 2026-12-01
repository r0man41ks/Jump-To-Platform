import cv2
import mediapipe as mp
import math
import time
import numpy as np
import pygame

pygame.init()
clock = pygame.time.Clock()
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
WIDTH, HEIGHT = (1152, 864)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
x, y = WIDTH // 2, HEIGHT - 350
pers_x, pers_y = 50, 100
wall_squares = [((200,200,200), 10, HEIGHT - 200, WIDTH - 20, 100), ((150,150,150), 30, HEIGHT - 500, 200, 50), ((150,150,150), WIDTH - 230, HEIGHT - 400, 200, 50), ((150,150,150), WIDTH // 2 - 165, HEIGHT - 450, 230, 50)]
jump_speed = 5
move_speed = 5
jump_height = 250
cur_jump_height = 0
is_jumping = False
can_jump = False
text = 'None'

last_save = time.time()
last_landmarks = {}

def check_collision(new_x, new_y, p_w, p_h, walls):
    player_rect = pygame.Rect(new_x, new_y, p_w, p_h)
    for wall in walls:
        wall_rect = pygame.Rect(wall[1], wall[2], wall[3], wall[4])
        if player_rect.colliderect(wall_rect):
            return True
    return False

with mp_pose.Pose(
        min_detection_confidence=0.3,
        min_tracking_confidence=0.3,
        model_complexity=0) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("Ошибка Камеры")
            break
        screen.fill((0, 0, 0))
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
            elif (abs(landmarks[29].y - landmarks[25].y) < 0.1 and abs(landmarks[30].y - landmarks[26].y) < 0.1) or (abs(landmarks[29].y - landmarks[23].y) < 0.1 and abs(landmarks[30].y - landmarks[24].y) < 0.1):
                text = "jump"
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
        pygame.draw.rect(screen, (0,0,255), pygame.Rect(x,y,pers_x, pers_y))
        for wall in wall_squares:
            pygame.draw.rect(screen, wall[0], (wall[1], wall[2], wall[3], wall[4]))
        if not check_collision(x,y+jump_speed, pers_x, pers_y, wall_squares) and not is_jumping:
            y += jump_speed
            can_jump = False
        elif not is_jumping:
            can_jump = True

        if is_jumping:
            y -= jump_speed
            cur_jump_height += jump_speed
            if cur_jump_height >= jump_height:
                is_jumping = False
        if check_collision(x,y-jump_speed, pers_x, pers_y, wall_squares):
            is_jumping = False

        if text == "going left" and not check_collision(x-move_speed,y, pers_x, pers_y, wall_squares):
            x -= move_speed
        elif text == "going right" and not check_collision(x+move_speed,y, pers_x, pers_y, wall_squares):
            x += move_speed
        elif text == "jump" and not is_jumping and can_jump:
            is_jumping = True
            can_jump = False
            cur_jump_height = 0

        pygame.display.flip()
        clock.tick(60)
        cv2.imshow('Определение позы', image)
        if cv2.waitKey(10) & 0xFF == 27:
            break
