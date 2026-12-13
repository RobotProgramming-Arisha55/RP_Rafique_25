import pygame
import random

pygame.display.init()
pygame.font.init()

width = 800
height = 600

screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Sailing Game")

clock = pygame.time.Clock()

player_x = width // 2
player_y = height - 100
player_speed = 5

purple = (150, 50, 200)

obstacles = []
obstacle_speed = 3
score = 0

font = pygame.font.Font(None, 36)
title_font = pygame.font.Font(None, 80)
white = (255, 255, 255)

waves = []

for i in range(35):
    waves.append([
        random.randint(0, width),
        random.randint(0, height),
        random.randint(10, 30)
    ])

phase = "phase1"

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if phase == "phase1" or phase == "phase3":
                    phase = "phase2"
                    player_x = width // 2
                    player_y = height - 100
                    obstacles.clear()
                    score = 0
                    obstacle_speed = 3

            if event.key == pygame.K_ESCAPE:
                running = False

    if phase == "phase1":
        screen.fill((35, 145, 185))

        title = title_font.render("SAILING GAME", True, white)
        instructions = font.render("Avoid the buoys and rocks!", True, white)
        start = font.render("Press SPACE to start", True, white)

        screen.blit(title, title.get_rect(center=(400, 200)))
        screen.blit(instructions, instructions.get_rect(center=(400, 300)))
        screen.blit(start, start.get_rect(center=(400, 400)))

        pygame.display.flip()
        clock.tick(60)
        continue

    if phase == "phase3":
        screen.fill((35, 145, 185))

        title = title_font.render("GAME OVER", True, white)
        result = font.render(f"Final score: {score}", True, white)
        restart = font.render("SPACE to restart | ESC to exit", True, white)

        screen.blit(title, title.get_rect(center=(400, 200)))
        screen.blit(result, result.get_rect(center=(400, 300)))
        screen.blit(restart, restart.get_rect(center=(400, 400)))

        pygame.display.flip()
        clock.tick(60)
        continue

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        player_x -= player_speed

    if keys[pygame.K_RIGHT]:
        player_x += player_speed

    if keys[pygame.K_UP]:
        player_y -= player_speed

    if keys[pygame.K_DOWN]:
        player_y += player_speed

    player_x = max(25, min(player_x, width - 25))
    player_y = max(40, min(player_y, height - 15))

    screen.fill((35, 145, 185))

    for wave in waves:
        wave[1] += 1

        if wave[1] > height:
            wave[1] = -10
            wave[0] = random.randint(0, width)

        x, y, length = wave

        pygame.draw.lines(screen, (100, 195, 220), False, [
            (x, y),
            (x + length // 3, y - 3),
            (x + 2 * length // 3, y),
            (x + length, y - 2)
        ], 2)

    if random.randint(1, 40) == 1:
        if random.random() < 0.7:
            obstacle_type = "buoy"
            w = 30
            h = 30
        else:
            obstacle_type = "rock"
            w = random.randint(60, 110)
            h = random.randint(40, 75)

        x = random.randint(w // 2, width - (w + 1) // 2)

        obstacles.append([x, -h, obstacle_type, w, h])

    player_rect = pygame.Rect(player_x - 25, player_y - 40, 50, 55)

    for obstacle in obstacles[:]:
        obstacle[1] += obstacle_speed

        x = obstacle[0]
        y = int(obstacle[1])
        obstacle_type = obstacle[2]
        w = obstacle[3]
        h = obstacle[4]

        if obstacle_type == "buoy":

            # Water shadow
            pygame.draw.ellipse(screen, (25, 115, 155),
                                (x - 18, y + 9, 36, 9))

            # Red buoy
            pygame.draw.polygon(screen, (230, 55, 45), [
                    (x - 15, y + 12),
                    (x - 7, y - 14),
                    (x + 7, y - 14),
                    (x + 15, y + 12)
            ])

            # White stripe
            pygame.draw.polygon(screen, (255, 255, 255), [
                    (x - 10, y - 4),
                    (x + 10, y - 4),
                    (x + 12, y + 3),
                    (x - 12, y + 3)
            ])

            # Base
            pygame.draw.ellipse(screen, (190, 35, 35),
                                    (x - 16, y + 8, 32, 8))

        else:
            # Water shadow
            pygame.draw.ellipse(screen, (25, 115, 155),
                    (x - w // 2 - 3, y - h // 2 + 6, w + 6, h))

            # Dark grey rock
            pygame.draw.ellipse(screen, (80, 85, 95),
                    (x - w // 2, y - h // 2, w, h))

            # Lighter upper surface
            pygame.draw.ellipse(screen, (130, 135, 145),
                    (x - w // 2 + 3, y - h // 2 + 2, w - 10, h - 9))

            # Highlight
            pygame.draw.ellipse(screen, (165, 170, 175),
                    (x - w // 3, y - h // 3, w // 3, h // 4))

        # Collision detection
        obstacle_rect = pygame.Rect(
            x - w // 2, y - h // 2, w, h
        )

        if player_rect.colliderect(obstacle_rect):
            phase = "phase3"
            break

        # Score and increasing difficulty
        if obstacle[1] > height + h // 2:
            obstacles.remove(obstacle)
            score += 1
            obstacle_speed += 0.1

    # Hull    
    pygame.draw.polygon(screen, purple, [
        (player_x - 25, player_y),
        (player_x + 25, player_y),
        (player_x + 15, player_y + 15),
        (player_x - 15, player_y + 15)
    ])

    # Sail
    pygame.draw.polygon(screen, purple, [
        (player_x, player_y - 40),
        (player_x, player_y - 5),
        (player_x + 22, player_y - 5)
    ])

    # Mast
    pygame.draw.line(screen, (255, 255, 255),
                (player_x, player_y),
                (player_x, player_y - 40), 2)

    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (20, 20))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

