import csv
import math
import os

import numpy as np
import rclpy
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Point, PoseStamped
from race_msgs.msg import DriveParam
from rclpy.node import Node


def yaw_from_quaternion(x: float, y: float, z: float, w: float) -> float:
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(siny_cosp, cosy_cosp)


class PurePursuitNode(Node):
    def __init__(self):
        super().__init__('pure_pursuit_node')
        self.declare_parameter('lookahead_distance', 0.70)
        self.declare_parameter('velocity', 1.5)
        self.declare_parameter('waypoint_file', 'waypoints_1.csv')

        self.lookahead_distance = float(self.get_parameter('lookahead_distance').value)
        self.velocity = float(self.get_parameter('velocity').value)
        waypoint_file = str(self.get_parameter('waypoint_file').value)

        self.goal = 0
        self.read_waypoints(waypoint_file)

        self.msg = DriveParam()
        self.msg.velocity = 0.0
        self.msg.angle = 0.0

        self.pub = self.create_publisher(DriveParam, '/drive_parameters', 1)
        self.goal_pub = self.create_publisher(Point, '/waypoint/goal', 1)
        self.create_subscription(PoseStamped, '/racecar_position_gazebo', self.callback, 1)

        self.timer = self.create_timer(1.0 / 40.0, self.send_command)
        self.get_logger().info(f'Pure pursuit started with {len(self.path_points_x)} waypoints from {waypoint_file}.')

    def read_waypoints(self, waypoint_file: str) -> None:
        if os.path.isabs(waypoint_file):
            filename = waypoint_file
        else:
            share_dir = get_package_share_directory('f1tenth_sim')
            filename = os.path.join(share_dir, 'waypoints', waypoint_file)

        path_points = []
        with open(filename, newline='') as f:
            for row in csv.reader(f):
                if len(row) >= 3:
                    path_points.append((float(row[0]), float(row[1]), float(row[2])))

        self.path_points_x = np.array([p[0] for p in path_points], dtype=float)
        self.path_points_y = np.array([p[1] for p in path_points], dtype=float)
        self.path_points_w = np.array([p[2] for p in path_points], dtype=float)
        self.dist_arr = np.zeros(len(self.path_points_y), dtype=float)

    def callback(self, data: PoseStamped) -> None:
        if len(self.path_points_x) == 0:
            return

        q = data.pose.orientation
        yaw = yaw_from_quaternion(q.x, q.y, q.z, q.w)
        x = data.pose.position.x
        y = data.pose.position.y

        self.dist_arr = np.hypot(self.path_points_x - x, self.path_points_y - y)
        goal_arr = np.where(
            (self.dist_arr < self.lookahead_distance + 0.3)
            & (self.dist_arr > self.lookahead_distance - 0.3)
        )[0]

        found = False
        v2 = (math.cos(yaw), math.sin(yaw))
        for idx in goal_arr:
            v1 = (float(self.path_points_x[idx] - x), float(self.path_points_y[idx] - y))
            temp_angle = self.find_angle(v1, v2)
            if abs(temp_angle) < math.pi / 2.0:
                self.goal = int(idx)
                found = True
                break

        if not found:
            self.goal = int(np.argmin(self.dist_arr))

        L = max(float(self.dist_arr[self.goal]), 1e-4)
        gvcx = float(self.path_points_x[self.goal] - x)
        gvcy = float(self.path_points_y[self.goal] - y)
        goal_x_veh = gvcx * math.cos(yaw) + gvcy * math.sin(yaw)
        goal_y_veh = gvcy * math.cos(yaw) - gvcx * math.sin(yaw)

        alpha = float(self.path_points_w[self.goal]) - yaw
        k = 2.0 * math.sin(alpha) / L
        angle = math.atan(k * 0.4) * 2.0
        angle = float(np.clip(angle, -0.4189, 0.4189))

        self.msg.angle = angle
        self.msg.velocity = self.velocity

        goal_point = Point(x=goal_x_veh, y=goal_y_veh, z=angle)
        self.goal_pub.publish(goal_point)

    def send_command(self) -> None:
        self.pub.publish(self.msg)

    @staticmethod
    def find_angle(v1, v2) -> float:
        cosang = v1[0] * v2[0] + v1[1] * v2[1]
        sinang = abs(v1[0] * v2[1] - v1[1] * v2[0])
        return math.atan2(sinang, cosang)


def main(args=None):
    rclpy.init(args=args)
    node = PurePursuitNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
