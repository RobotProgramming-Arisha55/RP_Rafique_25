#!/usr/bin/env python3

import rospy
from robotinfo_msgs.msg import GameUserMsg


class InfoUserNode:
    def __init__(self):
        rospy.init_node("info_user_node")

        self.publisher = rospy.Publisher(
            "/user_information",
            GameUserMsg,
            queue_size=1,
            latch=True
        )
        self.name = input("Enter your full name: ").strip()
        while not self.name:
            self.name = input("Please enter a name: ").strip()

        self.username = input("Enter your username: ").strip()
        while not self.username:
            self.username = input("Please enter a username: ").strip()

        while True:
            try:
                self.age = int(input("Enter your age: "))
                if self.age > 0:
                    break
                print("Age must be positive.")
            except ValueError:
                print("Please enter a number.")

        msg = GameUserMsg()
        msg.name = self.name
        msg.username = self.username
        msg.age = self.age

        self.publisher.publish(msg)

        rospy.loginfo("User information published.")

if __name__ == "__main__":
    node = InfoUserNode()
    rospy.spin()