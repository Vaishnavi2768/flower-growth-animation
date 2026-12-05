print("Flower program started!")

from importlib import import_module

try:
    pygame = import_module("pygame")
except ModuleNotFoundError as exc:
    if exc.name != "pygame":
        raise
    raise SystemExit(
        "The pygame package is not installed. Run: python -m pip install pygame"
    ) from exc
import math
import sys

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flower Growth Animation")

clock = pygame.time.Clock()

PINK = (255, 105, 180)
GREY = (130, 130, 130)
GREEN = (40, 160, 70)
YELLOW = (255, 220, 50)
BLACK = (0, 0, 0)

life = 0.0
t = 0.0
dt = 0.0

def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)

def smooth(life, start):
    return ease((life - start) / 0.12)

def mix(c1, c2, amount):
    return tuple(
        int(a + (b - a) * amount)
        for a, b in zip(c1, c2)
    )


def draw_leaf(x, y, side, t):
    # Leaf movement
    sway = math.sin(t * 2) * 4

    # Leaf direction
    direction = side

    start = (int(x), int(y))

    tip = (
        int(x + direction * 75),
        int(y - 35 + sway)
    )

    # Leaf shape
    mid_x = (start[0] + tip[0]) // 2
    mid_y = (start[1] + tip[1]) // 2

    points = [
        start,
        (mid_x, mid_y - 25),
        tip,
        (mid_x, mid_y + 15)
    ]

    pygame.draw.polygon(screen, (35, 160, 75), points)

    # Leaf centre vein
    pygame.draw.line(
        screen,
        (180, 230, 140),
        start,
        tip,
        2
    )

def stem(life):
    h = ease(life / 0.4) * 470
    points = []
    for i in range(900):
        y = h * i / 899
        x = 14 * math.sin(y / 80 + t)
        points.append((int(400 + x), int(550 - y)))

    pygame.draw.lines(screen, GREEN, False, points, 7)

    if life > 0.25:
        draw_leaf(points[350][0], points[350][1], -1, t)

    if life > 0.35:
        draw_leaf(points[550][0], points[550][1], 1, t)

    return points[-1]

def petals(count, opening, colour, cx, cy):
    for i in range(count):
        angle = 2 * math.pi * i / count

        length = 65 * opening
        width = 20 * opening

        points = []

        for j in range(13):
            u = j / 12
            along = (u - 0.5) * length
            across = math.sin(u * math.pi) * width

            for side in [-1, 1]:
                x = cx + math.cos(angle) * along - math.sin(angle) * across * side
                y = cy + math.sin(angle) * along + math.cos(angle) * across * side

                points.append((int(x), int(y)))

        pygame.draw.polygon(screen, colour, points)

def bloom(life, center):
    cx, cy = center

    for ring in range(4):
        opening = smooth(life, 0.42 + ring * 0.04)
        petals(ring * 6 + 5, opening * 1.3, PINK, cx, cy)

    pygame.draw.circle(screen, YELLOW, (cx, cy), 16)

def wilt(life, center):
    cx, cy = center

    droop = smooth(life, 0.75)
    colour = mix(PINK, GREY, droop)

    if droop > 0:
        for ring in range(4):
            count = ring * 6 + 5

            for i in range(count):
                angle = 2 * math.pi * i / count
                angle += droop * 0.5

                length = 65 * (1 - droop * 0.3)
                width = 20 * (1 - droop)

                x = cx + math.cos(angle) * length * 0.4
                y = cy + math.sin(angle) * length * 0.4 + droop * 35

                if width > 0.5:
                    pygame.draw.ellipse(
                        screen,
                        colour,
                        (int(x - width), int(y - 10),
                         int(width * 2), 20)
                    )

# Main animation loop
running = True

while running:
    dt = clock.tick(60) / 1000
    t += dt
    life += dt / 29

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    life = min(life, 1.0)

    screen.fill(BLACK)

    flower_center = stem(life)

    bloom(life, flower_center)
    wilt(life, flower_center)

    pygame.display.flip()

pygame.quit()
sys.exit()
