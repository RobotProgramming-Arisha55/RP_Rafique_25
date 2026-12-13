#!/usr/bin/env python3

import rospy
import pygame
from std_msgs.msg import String


class ControlNode:
    def __init__(self):
        rospy.init_node("control_node")

        self.publisher = rospy.Publisher(
            "/keyboard_control",
            String,
            queue_size=10
        )

        pygame.display.init()
        self.screen = pygame.display.set_mode((400, 150))
        pygame.display.set_caption("Keyboard Control")

    def run(self):
        clock = pygame.time.Clock()

        while not rospy.is_shutdown():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.publisher.publish("ESCAPE")
                    pygame.quit()
                    return

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.publisher.publish("SPACE")

                    elif event.key == pygame.K_ESCAPE:
                        self.publisher.publish("ESCAPE")
                        pygame.quit()
                        return

            keys = pygame.key.get_pressed()

            if keys[pygame.K_LEFT]:
                self.publisher.publish("LEFT")

            if keys[pygame.K_RIGHT]:
                self.publisher.publish("RIGHT")

            if keys[pygame.K_UP]:
                self.publisher.publish("UP")

            if keys[pygame.K_DOWN]:
                self.publisher.publish("DOWN")

            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    node = ControlNode()
    node.run()