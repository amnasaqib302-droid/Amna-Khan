"""
AMNA'S OPEN WORLD
A first-person pseudo-3D exploration game made with Python + Pygame.
Run: python -m pip install -r requirements.txt && python main.py
"""
import math
import random
import sys
import pygame

pygame.init()
WIDTH, HEIGHT = 1000, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AMNA'S OPEN WORLD")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 22, bold=True)
small = pygame.font.SysFont("consolas", 16)
BIG = pygame.font.SysFont("consolas", 48, bold=True)

# 0 = walkable, 1 = wall, 2 = collectible
WORLD = [
"1111111111111111",
"1000000000000001",
"1011100111011001",
"1000100000010001",
"1000101100010001",
"1000001000000001",
"1011001001100101",
"1000000000000001",
"1001100110011001",
"1000000000000001",
"1010011001001001",
"1000000000000001",
"1001100000110001",
"1000000000000001",
"1111111111111111",
]
MAP_H, MAP_W = len(WORLD), len(WORLD[0])
coins = {(2.5, 1.5), (6.5, 1.5), (11.5, 1.5), (14.5, 3.5),
         (3.5, 5.5), (8.5, 5.5), (13.5, 7.5), (1.5, 9.5),
         (6.5, 9.5), (11.5, 10.5), (4.5, 12.5), (13.5, 13.5)}
coins = {(int(x), int(y)) for x, y in coins}
player_x, player_y = 1.5, 1.5
angle = 0.0
FOV = math.pi / 3
MAX_DEPTH = 18
score = 0
won = False

def wall_at(x, y):
    ix, iy = int(x), int(y)
    return iy < 0 or iy >= MAP_H or ix < 0 or ix >= MAP_W or WORLD[iy][ix] == "1"

def cast_ray(ray_angle):
    sin_a, cos_a = math.sin(ray_angle), math.cos(ray_angle)
    distance = 0.02
    while distance < MAX_DEPTH:
        x = player_x + cos_a * distance
        y = player_y + sin_a * distance
        if wall_at(x, y):
            hit_x, hit_y = x % 1, y % 1
            edge = min(hit_x, 1-hit_x, hit_y, 1-hit_y)
            side = 0.72 if edge in (hit_x, 1-hit_x) else 1.0
            return distance, side
        distance += 0.025
    return MAX_DEPTH, 1.0

def draw_world():
    screen.fill((18, 22, 42))
    pygame.draw.rect(screen, (55, 49, 67), (0, HEIGHT//2, WIDTH, HEIGHT//2))
    pygame.draw.rect(screen, (29, 38, 63), (0, 0, WIDTH, HEIGHT//2))
    # distant horizon glow
    pygame.draw.rect(screen, (45, 57, 83), (0, HEIGHT//2-3, WIDTH, 6))
    for col in range(0, WIDTH, 2):
        ray = angle - FOV/2 + (col/WIDTH)*FOV
        dist, shade = cast_ray(ray)
        dist *= math.cos(ray-angle)
        wall_h = min(HEIGHT*1.7, HEIGHT/(dist+0.0001))
        brightness = max(28, min(220, int(205/(1+dist*0.16)*shade)))
        color = (int(brightness*.58), int(brightness*.78), brightness)
        y = HEIGHT/2-wall_h/2
        pygame.draw.rect(screen, color, (col, y, 2, wall_h))
    # glowing collectible markers in pseudo-3D
    for cx, cy in coins:
        dx, dy = cx+0.5-player_x, cy+0.5-player_y
        dist = math.hypot(dx, dy)
        rel = (math.atan2(dy, dx)-angle+math.pi)%(2*math.pi)-math.pi
        if abs(rel) < FOV/2 and dist > .25:
            sx = int((rel/FOV+.5)*WIDTH)
            size = max(4, min(42, int(230/(dist+0.2))))
            sy = HEIGHT//2 + int(HEIGHT/(dist+0.1)*.12)
            pygame.draw.circle(screen, (80, 45, 12), (sx, sy), size//2+4)
            pygame.draw.circle(screen, (255, 205, 50), (sx, sy), size//2)
            pygame.draw.circle(screen, (255, 245, 160), (sx-size//5, sy-size//5), max(2,size//6))
    draw_hud()

def draw_hud():
    panel = pygame.Surface((WIDTH, 54), pygame.SRCALPHA)
    panel.fill((7, 10, 24, 190))
    screen.blit(panel, (0, 0))
    screen.blit(font.render("AMNA'S OPEN WORLD", True, (235, 220, 255)), (18, 13))
    screen.blit(font.render(f"COINS: {score}/12", True, (255, 214, 75)), (WIDTH-190, 13))
    # minimap
    scale = 9
    ox, oy = 18, HEIGHT- MAP_H*scale-18
    for yy, row in enumerate(WORLD):
        for xx, cell in enumerate(row):
            color = (90, 110, 150) if cell == "1" else (28, 38, 55)
            pygame.draw.rect(screen, color, (ox+xx*scale, oy+yy*scale, scale-1, scale-1))
    for cx, cy in coins:
        pygame.draw.circle(screen, (255, 210, 55), (ox+cx*scale+4, oy+cy*scale+4), 2)
    pygame.draw.circle(screen, (255, 110, 180), (int(ox+player_x*scale), int(oy+player_y*scale)), 4)
    screen.blit(small.render("WASD move | Arrows turn | ESC quit", True, (225, 225, 240)), (WIDTH-350, HEIGHT-28))

def move(dx, dy):
    global player_x, player_y, score, won
    nx, ny = player_x+dx, player_y+dy
    if not wall_at(nx+math.copysign(.18, dx) if dx else nx, player_y):
        player_x = nx
    if not wall_at(player_x, ny+math.copysign(.18, dy) if dy else ny):
        player_y = ny
    cell = (int(player_x), int(player_y))
    if cell in coins:
        coins.remove(cell)
        score += 1
        if score == 12:
            won = True

def draw_win():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((8, 10, 25, 215))
    screen.blit(overlay, (0, 0))
    title = BIG.render("WORLD EXPLORER!", True, (255, 220, 100))
    sub = font.render("You collected all 12 coins!", True, (240, 240, 255))
    again = small.render("Press R to explore again  |  ESC to quit", True, (190, 200, 225))
    screen.blit(title, title.get_rect(center=(WIDTH//2, HEIGHT//2-55)))
    screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2+5)))
    screen.blit(again, again.get_rect(center=(WIDTH//2, HEIGHT//2+55)))

running = True
while running:
    dt = min(clock.tick(60)/1000, .05)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_r and won:
                player_x, player_y, angle, score, won = 1.5, 1.5, 0.0, 0, False
                coins = {(2,1),(6,1),(11,1),(14,3),(3,5),(8,5),(13,7),(1,9),(6,9),(11,10),(4,12),(13,13)}
    keys = pygame.key.get_pressed()
    if not won:
        turn = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        angle += turn * 1.8 * dt
        forward = (keys[pygame.K_w] or keys[pygame.K_UP]) - (keys[pygame.K_s] or keys[pygame.K_DOWN])
        strafe = keys[pygame.K_e] - keys[pygame.K_q]
        speed = 2.7 * dt
        if forward:
            move(math.cos(angle)*forward*speed, math.sin(angle)*forward*speed)
        if strafe:
            move(math.cos(angle+math.pi/2)*strafe*speed, math.sin(angle+math.pi/2)*strafe*speed)
    draw_world()
    if won:
        draw_win()
    pygame.display.flip()

pygame.quit()
sys.exit()
