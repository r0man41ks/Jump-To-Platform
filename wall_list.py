WIDTH, HEIGHT = (1000, 700)
size_small = (144, 50)
size_medium = (255, 50)
size_big = (143,132)
platform_color = (150, 150, 150)
pogreshonst = 25
# wall_squares = [[(200,200,200), 10, HEIGHT - 100, WIDTH - 20, 100],
#                 [(200,200,200), 0, -4000, 1, 8000],
#                 [(200,200,200), 999, -4000, 1, 8000],
#                 [platform_color, 0, HEIGHT - 300, 200, 50],
#                 [platform_color, 200, HEIGHT - 550, 200, 50],
#                 [platform_color, 400, HEIGHT - 700, 200, 50],
#                 [platform_color, 600, HEIGHT - 900, 200, 50],
#                 [platform_color, 800, HEIGHT - 1100, 200, 50],
#                 [platform_color, 500, HEIGHT - 1300, 200, 50],
#                 [platform_color, 500, HEIGHT - 1450, 50, 150],
#                 [platform_color, 450, HEIGHT - 1450, 100, 50],
#                 [platform_color, 0, HEIGHT - 1500, 200, 50]]
#                 #[platform_color, 300, HEIGHT - 1700, 500, 50],
#                 #[platform_color, 600, HEIGHT - 1900, 100, 200],
#                 #[platform_color, 900, HEIGHT - 1900, 100, 50]]
wall_squares = [["pillar.png", 0, -4000, 20, 4000+HEIGHT],
                ["pillar.png", 980, -4000, 20, 4000+HEIGHT],
                ["middle_p.png", 10, HEIGHT - 100, WIDTH - 20, 100],
                ["middle_p.png", 0, HEIGHT - 300, size_medium[0], size_medium[1]],
                ["middle_p.png", 200, HEIGHT - 550, size_medium[0], size_medium[1]],
                ["middle_p.png", 500, HEIGHT - 700, size_medium[0], size_medium[1]],
                ["middle_p.png", 700, HEIGHT - 900, size_medium[0], size_medium[1]],
                ["small_p.png", 400, HEIGHT - 900, size_small[0], size_small[1]],
                ["middle_p.png", 0, HEIGHT - 1000, size_medium[0], size_medium[1]],
                ["big_p.png", WIDTH//2 - 200, HEIGHT - 1200, size_big[0], size_big[1]]]
