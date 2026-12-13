#!/usr/bin/env python3

import rospy
from std_msgs.msg import Int64
from robotinfo_msgs.msg import GameUserMsg


class ResultGameNode:
    def __init__(self):
        rospy.init_node("result_game_node")

        self.username = ""

        self.user_sub = rospy.Subscriber(
            "/user_information",
            GameUserMsg,
            self.user_callback
        )

        self.result_sub = rospy.Subscriber(
            "/result_information",
            Int64,
            self.result_callback
        )

    def user_callback(self, msg):
        self.username = msg.username

    def result_callback(self, msg):
        self.score = msg.data

        rospy.loginfo(
            "Player: %s | Final score: %d",
            self.username,
            self.score
        )

if __name__ == "__main__":
    node = ResultGameNode()
    rospy.spin()