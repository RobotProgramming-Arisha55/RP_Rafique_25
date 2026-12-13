#!/usr/bin/env python3

import pygame
import random
import rospy

from std_msgs.msg import String, Int64
from robotinfo_msgs.msg import GameUserMsg


class GameNode:
    def __init__(self):
        rospy.init_node("game_node")

        self.player_name = ""
        self.username = ""
        self.phase = "phase1"
        self.score = 0


        self.result_pub = rospy.Publisher(
            "/result_information",
            Int64,
            queue_size=10
        )

        pygame.display.init()
        pygame.font.init()

        self.width = 800
        self.height = 600

        self.screen = pygame.display.set_mode(
            (self.width, self.height)
        )
        pygame.display.set_caption("Sailing Game")

        self.clock = pygame.time.Clock()

        self.player_x = self.width // 2
        self.player_y = self.height - 100
        self.player_speed = 5

        self.purple = (150, 50, 200)
        self.white = (255, 255, 255)

        self.obstacles = []
        self.obstacle_speed = 3

        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 80)

        self.waves = []

        for i in range(35):
            self.waves.append([
                random.randint(0, self.width),
                random.randint(0, self.height),
                random.randint(10, 30)
            ])

        self.control_sub = rospy.Subscriber(
            "/keyboard_control",
            String,
            self.control_callback
        )

        self.user_sub = rospy.Subscriber(
            "/user_information",
            GameUserMsg,
            self.user_callback
        )

    def user_callback(self, msg):
        self.player_name = msg.name
        self.username = msg.username
        self.age = msg.age

        rospy.loginfo("Player received: %s", self.username)

    def control_callback(self, msg):
        command = msg.data

        if command == "ESCAPE":
            rospy.signal_shutdown("Game closed")
            return

        if command == "SPACE":
            if self.phase in ("phase1", "phase3"):
                if not self.username:
                    rospy.logwarn("Waiting for player information")
                    return

                self.phase = "phase2"
                self.player_x = self.width // 2
                self.player_y = self.height - 100
                self.obstacles.clear()
                self.score = 0
                self.obstacle_speed = 3

                rospy.loginfo("Game started")

        if self.phase == "phase2":
            if command == "LEFT":
                self.player_x -= self.player_speed

            elif command == "RIGHT":
                self.player_x += self.player_speed

            elif command == "UP":
                self.player_y -= self.player_speed

            elif command == "DOWN":
                self.player_y += self.player_speed

            self.player_x = max(25, min(self.player_x, self.width - 25))
            self.player_y = max(40, min(self.player_y, self.height - 15))

    def welcome(self):
        self.screen.fill((35, 145, 185))

        title = self.title_font.render(
            "SAILING GAME", True, self.white
        )

        welcome = self.font.render(
            f"Welcome {self.player_name}!", True, self.white
        )

        instructions = self.font.render(
            "Avoid the buoys and rocks!", True, self.white
        )

        start = self.font.render(
            "Press SPACE to start", True, self.white
        )

        self.screen.blit(title, title.get_rect(center=(400, 150)))
        self.screen.blit(welcome, welcome.get_rect(center=(400, 250)))
        self.screen.blit(instructions, instructions.get_rect(center=(400, 320)))
        self.screen.blit(start, start.get_rect(center=(400, 420)))    
    
    
    def game(self):
        self.screen.fill((35, 145, 185))

        for wave in self.waves:
            wave[1] += 1

            if wave[1] > self.height:
                wave[1] = -10
                wave[0] = random.randint(0, self.width)

            x, y, length = wave

            pygame.draw.lines(self.screen, (100, 195, 220), False, [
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

            x = random.randint(w // 2, self.width - (w + 1) // 2)

            self.obstacles.append([x, -h, obstacle_type, w, h])

        player_rect = pygame.Rect(
            self.player_x - 25, self.player_y - 40, 50, 55
        )

        for obstacle in self.obstacles[:]:
            obstacle[1] += self.obstacle_speed

            x = obstacle[0]
            y = int(obstacle[1])
            obstacle_type = obstacle[2]
            w = obstacle[3]
            h = obstacle[4]

            if obstacle_type == "buoy":
                # Water shadow
                pygame.draw.ellipse(self.screen, (25, 115, 155),
                                    (x - 18, y + 9, 36, 9))

                # Red buoy
                pygame.draw.polygon(self.screen, (230, 55, 45), [
                    (x - 15, y + 12),
                    (x - 7, y - 14),
                    (x + 7, y - 14),
                    (x + 15, y + 12)
                ])

                # White stripe
                pygame.draw.polygon(self.screen, self.white, [
                    (x - 10, y - 4),
                    (x + 10, y - 4),
                    (x + 12, y + 3),
                    (x - 12, y + 3)
                ])

                # Base
                pygame.draw.ellipse(self.screen, (190, 35, 35),
                                    (x - 16, y + 8, 32, 8))

            else:
                # Water shadow
                pygame.draw.ellipse(self.screen, (25, 115, 155),
                    (x - w // 2 - 3, y - h // 2 + 6, w + 6, h))

                # Dark grey rock
                pygame.draw.ellipse(self.screen, (80, 85, 95),
                    (x - w // 2, y - h // 2, w, h))

                # Lighter upper surface
                pygame.draw.ellipse(self.screen, (130, 135, 145),
                    (x - w // 2 + 3, y - h // 2 + 2, w - 10, h - 9))

                # Highlight
                pygame.draw.ellipse(self.screen, (165, 170, 175),
                    (x - w // 3, y - h // 3, w // 3, h // 4))

            # Collision detection
            obstacle_rect = pygame.Rect(
                x - w // 2, y - h // 2, w, h
            )

            if player_rect.colliderect(obstacle_rect):
                self.phase = "phase3"

                self.result_pub.publish(Int64(data=self.score))

                rospy.loginfo("Game over! Score: %d", self.score)
                break

            # Score and increasing difficulty
            if obstacle[1] > self.height + h // 2:
                self.obstacles.remove(obstacle)
                self.score += 1
                self.obstacle_speed += 0.1

        # Hull
        pygame.draw.polygon(self.screen, self.purple, [
            (self.player_x - 25, self.player_y),
            (self.player_x + 25, self.player_y),
            (self.player_x + 15, self.player_y + 15),
            (self.player_x - 15, self.player_y + 15)
        ])

        # Sail
        pygame.draw.polygon(self.screen, self.purple, [
            (self.player_x, self.player_y - 40),
            (self.player_x, self.player_y - 5),
            (self.player_x + 22, self.player_y - 5)
        ])

        # Mast
        pygame.draw.line(self.screen, self.white,
                         (self.player_x, self.player_y),
                         (self.player_x, self.player_y - 40), 2)

        score_text = self.font.render(
            f"Score: {self.score}", True, self.white
        )

        self.screen.blit(score_text, (20, 20))

    def final(self):
        self.screen.fill((35, 145, 185))

        title = self.title_font.render(
            "GAME OVER", True, self.white
        )

        result = self.font.render(
            f"Final score: {self.score}", True, self.white
        )

        restart = self.font.render(
            "SPACE to restart | ESC to exit", True, self.white
        )

        self.screen.blit(title, title.get_rect(center=(400, 200)))
        self.screen.blit(result, result.get_rect(center=(400, 300)))
        self.screen.blit(restart, restart.get_rect(center=(400, 400)))

    def run(self):
        rospy.loginfo("Game node started")

        while not rospy.is_shutdown():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    rospy.signal_shutdown("Window closed")
                    break

            if self.phase == "phase1":
                self.welcome()

            elif self.phase == "phase2":
                self.game()

            elif self.phase == "phase3":
                self.final()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()

if __name__ == "__main__":
    node = GameNode()
    node.run()