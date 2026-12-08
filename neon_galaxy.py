
import pygame
import numpy as np
import math
import random

# Initialize pygame
pygame.init()

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Galaxy")

clock = pygame.time.Clock()

# Colors
BLACK = (3, 2, 15)
CYAN = (0, 255, 255)
PURPLE = (180, 0, 255)
PINK = (255, 0, 150)
BLUE = (30, 100, 255)

center_x = WIDTH // 2
center_y = HEIGHT // 2

# Create stars
stars = []

for _ in range(300):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.uniform(0.5, 2.5),
        random.randint(100, 255)
    ])

# Create galaxy particles
particles = []

for _ in range(1800):
    angle = random.uniform(0, math.pi * 2)
    radius = random.uniform(20, 320)

    particles.append([
        angle,
        radius,
        random.choice([CYAN, PURPLE, PINK, BLUE]),
        random.uniform(1, 3)
    ])

# Glow function
def draw_glow(surface, x, y, radius, color):
    glow_surface = pygame.Surface(
        (radius * 6, radius * 6),
        pygame.SRCALPHA
    )

    cx = radius * 3
    cy = radius * 3

    for i in range(6, 0, -1):
        r = radius * i / 2
        alpha = int(15 + (6 - i) * 30)

        pygame.draw.circle(
            glow_surface,
            (*color, alpha),
            (cx, cy),
            int(r)
        )

    surface.blit(
        glow_surface,
        (int(x - cx), int(y - cy)),
        special_flags=pygame.BLEND_ADD
    )

# Main loop
running = True
rotation = 0

while running:

    screen.fill(BLACK)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Draw background stars
    for star in stars:
        x, y, size, brightness = star

        color = (brightness, brightness, brightness)

        pygame.draw.circle(
            screen,
            color,
            (int(x), int(y)),
            max(1, int(size))
        )

        # Twinkling effect
        star[3] = random.randint(100, 255)

    # Galaxy rotation
    rotation += 0.003

    # Draw galaxy particles
    for particle in particles:

        angle, radius, color, size = particle

        # Spiral structure
        spiral_angle = angle + rotation + radius * 0.006

        x = center_x + math.cos(spiral_angle) * radius
        y = center_y + math.sin(spiral_angle) * radius * 0.55

        # Add spiral glow
        draw_glow(
            screen,
            x,
            y,
            int(size * 2),
            color
        )

        pygame.draw.circle(
            screen,
            color,
            (int(x), int(y)),
            max(1, int(size))
        )

    # Bright galaxy core
    draw_glow(
        screen,
        center_x,
        center_y,
        45,
        CYAN
    )

    draw_glow(
        screen,
        center_x,
        center_y,
        25,
        PINK
    )

    pygame.draw.circle(
        screen,
        (255, 255, 255),
        (center_x, center_y),
        8
    )

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
