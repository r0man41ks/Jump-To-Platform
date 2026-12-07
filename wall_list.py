import pygame
import math
WIDTH, HEIGHT = (1000, 700)
size_small = (144, 50)
size_medium = (255, 50)
size_big = (143,132)
platform_color = (150, 150, 150)
pogreshonst = 25

pygame.init()
pygame.display.set_mode((1,1))

def load_image(name, width, height):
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

pillar = load_image("pillar.png", 20, 2000 + HEIGHT + pogreshonst * 2)
middle_p = load_image("middle_p.png", size_medium[0], size_medium[1] + pogreshonst * 2)
small_p = load_image("small_p.png", size_small[0], size_small[1] + pogreshonst * 2)
big_p = load_image("big_p.png", size_big[0], size_big[1] + pogreshonst * 2)

wall_squares = [[pillar, 0, -2000, 20, 2000+HEIGHT],
                [pillar, 980, -2000, 20, 2000+HEIGHT],
                [middle_p, 10, HEIGHT - 200, size_medium[0], size_medium[1]],
                [middle_p, 10 + size_medium[0], HEIGHT - 200, size_medium[0], size_medium[1]],
                [middle_p, 10 + size_medium[0] * 2, HEIGHT - 200, size_medium[0], size_medium[1]],
                [middle_p, 10 + size_medium[0] * 3, HEIGHT - 200, size_medium[0], size_medium[1]],
                [middle_p, 0, HEIGHT - 300, size_medium[0], size_medium[1]],
                [middle_p, 200, HEIGHT - 550, size_medium[0], size_medium[1]],
                [middle_p, 500, HEIGHT - 700, size_medium[0], size_medium[1]],
                [middle_p, 700, HEIGHT - 900, size_medium[0], size_medium[1]],
                [small_p, 350, HEIGHT - 900, size_small[0], size_small[1]],
                [middle_p, 0, HEIGHT - 1100, size_medium[0], size_medium[1]],
                [middle_p, 400, HEIGHT - 1300, size_medium[0], size_medium[1]],
                [big_p, WIDTH//2 + 200, HEIGHT - 1500, size_big[0], size_big[1]],
                [middle_p, 350, HEIGHT - 1700, size_medium[0], size_medium[1]],
                [middle_p, 50, HEIGHT - 1900, size_medium[0], size_medium[1]],
                [small_p, 400, HEIGHT - 2100, size_small[0], size_small[1]],
                [big_p, 700, HEIGHT - 2200, size_big[0], size_big[1]],
                [middle_p, 300, HEIGHT - 2400, size_medium[0], size_medium[1]]]
