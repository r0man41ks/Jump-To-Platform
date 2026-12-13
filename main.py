import cv2
import mediapipe as mp
import math
import time
import numpy as np
import pygame
import random

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

import wall_list

clock = pygame.time.Clock()
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose
mp_hands = mp.solutions.hands
font_size = 50
font = pygame.font.Font("fonts/main_menu.ttf", font_size)
cd_font = pygame.font.Font("fonts/main_menu.ttf", font_size * 2)
cd_font.bold = True
FPS = 30

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
WIDTH, HEIGHT = (1000, 700)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
x, y = WIDTH // 2, HEIGHT - 350
pers_x, pers_y = 65, 128
wall_squares = [list(wall) for wall in wall_list.wall_squares]
jump_speed = 10
move_speed = 7
jump_height = 300
cur_jump_height = 0
is_jumping = False
can_jump = False
text = 'None'
is_flipped = False
speed_up = 0.8
height = 0
clouds_move_x = 0
gamemode = "menu"
game_over = False
count_down = 6
cursor_smooth_x = WIDTH // 2
cursor_smooth_y = HEIGHT // 2

gg_sounded = False
oh_no_sounded = False

last_save = time.time()
last_landmarks = {}

click_cooldown = 0

def draw_camera(frame, screen):
    camera_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    camera_rgb = cv2.resize(camera_rgb, (320, 240))
    camera_surface = pygame.surfarray.make_surface(
        np.transpose(camera_rgb, (1, 0, 2))
    )
    camera_x = WIDTH - 320
    camera_y = HEIGHT - 240
    screen.blit(camera_surface, (camera_x, camera_y))

def load_image(name:str, width:int, height:int):
    try:
        return pygame.transform.scale(pygame.image.load("images/"+name).convert_alpha(), (width, height))
    except:
        erorr_surf = pygame.Surface((width, height))
        pygame.draw.rect(erorr_surf, (0, 0, 0), pygame.Rect(0, 0, width//2, height//2))
        pygame.draw.rect(erorr_surf, (139, 0, 255), pygame.Rect(width//2, 0, math.ceil(width / 2), height // 2))
        pygame.draw.rect(erorr_surf, (139, 0, 255), pygame.Rect(0, height//2, width // 2, height // 2))
        pygame.draw.rect(erorr_surf, (0, 0, 0),
                         pygame.Rect(width // 2, height//2, math.ceil(width/2), math.ceil(height / 2)))
        return erorr_surf

walk = [load_image("13.png", pers_x, pers_y), load_image("14.png", pers_x, pers_y)]
walk_frame = 0
idle = [load_image("01.png", pers_x, pers_y), load_image("02.png", pers_x, pers_y), load_image("03.png", pers_x, pers_y), load_image("04.png", pers_x, pers_y)]
idle_frame = 0
jump_img = load_image("jump.png", pers_x + 10, pers_y)
king = load_image("king.png", 137,206)

walk_flipped = [pygame.transform.flip(img, True, False) for img in walk]
idle_flipped = [pygame.transform.flip(img, True, False) for img in idle]
jump_img_flipped = pygame.transform.flip(jump_img, True, False)

clouds_list = []
bg_image = load_image('background.png', WIDTH, HEIGHT)
menu_bg_image = load_image('bg.png', WIDTH, HEIGHT)
title = load_image('title.png', WIDTH, 400)
absolute = load_image('absolute.png', 500, 500)

arrow_r = load_image("arrow.png", 36, 55)
arrow_l = pygame.transform.flip(load_image("arrow.png", 36, 55), True, False)

menu_buttons = [["Играть", 100, HEIGHT-300, False, "prepare", load_image("shadow.png", 200,100)], ["Выйти", 100, HEIGHT-220, False, "exit", load_image("shadow.png", 200,100)]]
gameover_buttons = [["Играть снова", 100, HEIGHT-300, False, "prepare", load_image("shadow.png", 400,100)], ["Выйти в меню", 100, HEIGHT-220, False, "menu", load_image("shadow.png", 450,100)]]
text_shadow = load_image("shadow.png", 400,100)

def load_sound(name: str, volume: int):
    try:
        sound = pygame.mixer.Sound("sounds/" + name)
        sound.set_volume(volume)
        return sound
    except:
        return pygame.mixer.Sound(buffer=b'\x00' * 4)

bg_menu = load_sound("bg_menu.mp3", 0.5)
git_good = load_sound("hornet_gitgud.mp3", 1)
oh_no = load_sound("hornet_shaa.mp3", 1)

for i in range(-1, 5):
    clouds_list.append(pygame.transform.flip(load_image("cloud.png", 562, 323), random.choice([True, False]), False))
def check_collision(new_x, new_y, p_w, p_h, walls):
    player_rect = pygame.Rect(new_x, new_y, p_w, p_h)
    for wall in walls:
        wall_rect = pygame.Rect(wall[1], wall[2], wall[3], wall[4])
        if player_rect.colliderect(wall_rect):
            return True
    return False

bg_menu.play(-1)
with mp_pose.Pose(min_detection_confidence=0.3, min_tracking_confidence=0.3, model_complexity=0) as pose, \
     mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7, model_complexity=0) as hands:
    while cap.isOpened():
        ret, frame = cap.read()
        pygame.event.pump()
        if not ret:
            break
        if click_cooldown > 0:
            click_cooldown -= 1
        keys = pygame.key.get_pressed()
        mouse_x, mouse_y = pygame.mouse.get_pos()
        for event in pygame.event.get():
                if gamemode == 'menu':
                    for button in menu_buttons:
                        text_surf = font.render(button[0], True, (255, 255, 255))
                        button_rect = text_surf.get_rect(topleft=(button[1], button[2]))
                        if button_rect.collidepoint(mouse_x, mouse_y):
                            button[3] = True
                        else:
                            button[3] = False
                if gamemode == 'game' and game_over:
                    for button in gameover_buttons:
                        text_surf = font.render(button[0], True, (255, 255, 255))
                        button_rect = text_surf.get_rect(topleft=(button[1], button[2]))
                        if button_rect.collidepoint(mouse_x, mouse_y):
                            button[3] = True
                        else:
                            button[3] = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if gamemode == 'menu':
                        for button in menu_buttons:
                            if button[3]:
                                gamemode = button[4]
                    if gamemode == 'game' and game_over:
                        for button in gameover_buttons:
                            if button[3]:
                                gamemode = button[4]
                                height = 0
                                wall_squares = [list(wall) for wall in wall_list.wall_squares]
                                game_over = False
                                speed_up = 0.8
                                x, y = WIDTH // 2, HEIGHT - 350
                                is_jumping = False
                                can_jump = False
                                cur_jump_height = 0
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = cv2.flip(image, 1)
        image.flags.writeable = False
        results = pose.process(image)
        results_hands = hands.process(image)
        image.flags.writeable = True
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=0),
                connection_drawing_spec=mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2)
            )
        if results_hands.multi_hand_landmarks:
            mp_drawing.draw_landmarks(
                image, results_hands.multi_hand_landmarks[0], mp_hands.HAND_CONNECTIONS,
                landmark_drawing_spec=mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=0),
                connection_drawing_spec=mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2)
            )
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        #руки
        if results_hands.multi_hand_landmarks and (gamemode == "menu" or (gamemode == "game" and game_over)):
            hand_landmarks = results_hands.multi_hand_landmarks[0].landmark
            index_tip = hand_landmarks[8]
            thumb_tip = hand_landmarks[4]
            target_x = int((1.0 - index_tip.x) * WIDTH)
            target_y = int(index_tip.y * HEIGHT)
            target_x = max(0, min(WIDTH - 1, target_x))
            target_y = max(0, min(HEIGHT - 1, target_y))
            cursor_smooth_x = cursor_smooth_x + (target_x - cursor_smooth_x) * 0.25
            cursor_smooth_y = cursor_smooth_y + (target_y - cursor_smooth_y) * 0.25
            final_x = int(cursor_smooth_x)
            final_y = int(cursor_smooth_y)
            current_mouse_x, current_mouse_y = pygame.mouse.get_pos()

            if abs(final_x - current_mouse_x) > 2 or abs(final_y - current_mouse_y) > 2:
                pygame.mouse.set_pos(WIDTH - final_x, final_y)
            distance = math.sqrt((index_tip.x - thumb_tip.x) ** 2 + (index_tip.y - thumb_tip.y) ** 2)
            if distance < 0.05 and click_cooldown == 0:
                pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, {'button': 1, 'pos': (WIDTH - final_x, final_y)}))
                click_cooldown = 30

        #позы
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            if time.time() - last_save >= 0.3:
                last_landmarks = landmarks
                last_save = time.time()
            x1 = landmarks[29].x
            x2 = landmarks[30].x
            y1 = landmarks[29].y
            y2 = landmarks[30].y
            dist = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            jumpY = 0.08
            if (last_landmarks != {} and landmarks[31].y - last_landmarks[31].y >= jumpY) and (landmarks[32].y - last_landmarks[32].y >= jumpY):
                text = "jump"
            elif (abs(landmarks[29].y - landmarks[25].y) < 0.1 and abs(landmarks[30].y - landmarks[26].y) < 0.1) or (abs(landmarks[29].y - landmarks[23].y) < 0.1 and abs(landmarks[30].y - landmarks[24].y) < 0.1):
                text = "jump"
            elif landmarks[12].z * landmarks[11].z < 0:
                if dist > 0.07:
                    text = "going "
                else:
                    text = "idle "
                if landmarks[12].z > 0:
                    text += "left"
                else:
                    text += "right"
            elif landmarks[15].y < landmarks[0].y and landmarks[16].y < landmarks[0].y:
                text = "king"
            else:
                text = "idle"

        # отрисовка персов
        if gamemode == 'game':
            if not gg_sounded:
                git_good.play()
                gg_sounded = True
            screen.blit(bg_image, (0, 0))
            if not text == "king" or is_jumping or not check_collision(x, y + jump_speed, pers_x, pers_y, wall_squares):
                if is_flipped:
                    if is_jumping or not check_collision(x, y + jump_speed, pers_x, pers_y, wall_squares):
                        screen.blit(jump_img, (x, y))
                    elif "going left" == text:
                        screen.blit(walk[walk_frame], (x, y))
                    else:
                        screen.blit(idle_flipped[idle_frame], (x, y))
                else:
                    if is_jumping or not check_collision(x, y + jump_speed, pers_x, pers_y, wall_squares):
                        screen.blit(jump_img_flipped, (x, y))
                    elif "going right" == text:
                        screen.blit(walk_flipped[walk_frame], (x, y))
                    else:
                        screen.blit(idle[idle_frame], (x, y))
            else:
                screen.blit(king, (x - 110, y - 70))
            idle_frame = (idle_frame + 1) % (len(idle))
            walk_frame = (walk_frame + 1) % (len(walk))
            for wall in wall_squares:
                if (wall[4]+wall_list.pogreshonst * 2) + wall[2] >= 0 or wall[2] < HEIGHT:
                    screen.blit(wall[0], (wall[1], wall[2]-wall_list.pogreshonst))
                if not game_over:
                    wall[2] = wall[2] + speed_up//1
            if not check_collision(x,y+jump_speed, pers_x, pers_y, wall_squares) and not is_jumping:
                y += jump_speed
                can_jump = False
            elif not check_collision(x,y+speed_up, pers_x, pers_y, wall_squares) and not is_jumping:
                y += speed_up
                can_jump = True
            elif not is_jumping:
                can_jump = True
            speed_up += 0.001
            height += speed_up
            if is_jumping:
                y -= jump_speed
                cur_jump_height += jump_speed
                if cur_jump_height >= jump_height:
                    is_jumping = False
            if check_collision(x,y-jump_speed, pers_x, pers_y, wall_squares):
                is_jumping = False

            if not game_over and not text == "king":
                if text == "going left" and not check_collision(x-move_speed,y, pers_x, pers_y, wall_squares):
                    x -= move_speed
                    is_flipped = True
                elif text == "going right" and not check_collision(x+move_speed,y, pers_x, pers_y, wall_squares):
                    x += move_speed
                    is_flipped = False
                elif text == "jump" and not is_jumping and can_jump:
                    is_jumping = True
                    can_jump = False
                    cur_jump_height = 0
            screen.blit(text_shadow, (0, -10))
            screen.blit(font.render(f"Высота: {int(height//100)}", True, (255, 255, 255)), (10,10))
            for cloud_id in range(len(clouds_list)):
                screen.blit(clouds_list[cloud_id], (((WIDTH // 5) * (cloud_id-1) + clouds_move_x)%(WIDTH+clouds_list[cloud_id].get_width())-clouds_list[cloud_id].get_width(), HEIGHT - 150))
            clouds_move_x += 1
            if y >= HEIGHT and not game_over:
                game_over = True
                click_cooldown = 30
            if game_over:
                speed_up = 0
                if not oh_no_sounded:
                    oh_no_sounded = True
                    oh_no.play()
                screen.blit(text_shadow, (0,50))
                screen.blit(text_shadow, (0, 100))
                screen.blit(font.render(f"Вы упали :(", True, (255, 255, 255)), (10,70))
                screen.blit(font.render(f"Сыграть снова?", True, (255, 255, 255)), (10, 120))
                for button in gameover_buttons:
                    screen.blit(button[5], (button[1] - 10, button[2] - 20))
                    screen.blit(font.render(button[0], True, (255, 255, 255)), (button[1], button[2]))
                    button_rect = text_surf.get_rect(topleft=(button[1], button[2]))
                    if button[3]:
                        screen.blit(arrow_l, (button_rect.x - 40, button_rect.y))
                        screen.blit(arrow_r, (button_rect.x + button_rect.width + 4, button_rect.y))
                #screen.blit(font.render(f"Выйти - ESC", True, (255, 255, 255)), (10, 110))
        if gamemode == 'menu':
            screen.blit(menu_bg_image, (0,0))
            screen.blit(title, (0,-50))
            gg_sounded = False
            oh_no_sounded = False
            for button in menu_buttons:
                screen.blit(button[5], (button[1] - 10, button[2] - 20))
                screen.blit(font.render(button[0], True, (255, 255, 255)), (button[1], button[2]))
                button_rect = text_surf.get_rect(topleft=(button[1], button[2]))
                if button[3]:
                    screen.blit(arrow_l, (button_rect.x - 40, button_rect.y))
                    screen.blit(arrow_r, (button_rect.x + button_rect.width + 4, button_rect.y))
        if gamemode == 'exit':
            break
        if gamemode == "prepare":
            screen.blit(menu_bg_image, (0,0))
            screen.blit(absolute, (WIDTH//2-250, HEIGHT//2 - 250))
            screen.blit(cd_font.render(f"{int(count_down)}", True, (0,0,0)), (WIDTH//2 - font_size + 20, HEIGHT//2 - font_size))
            count_down -= 3 / FPS
            gg_sounded = False
            oh_no_sounded = False
            if count_down <= 1:
                gamemode = "game"
                count_down = 6
        draw_camera(image, screen)
        pygame.display.flip()
        clock.tick(FPS)

cap.release()
cv2.destroyAllWindows()
pygame.quit()