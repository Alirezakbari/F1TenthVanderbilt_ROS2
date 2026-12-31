import math
import os

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node


def yaw_from_quaternion(x: float, y: float, z: float, w: float) -> float:
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(siny_cosp, cosy_cosp)


class WaypointLoggerNode(Node):
    def __init__(self):
        super().__init__('waypoint_logger')
        default_path = os.path.expanduser('~/f1tenth_waypoints.csv')
        self.declare_parameter('output_file', default_path)
        self.output_file = str(self.get_parameter('output_file').value)
        self._file = open(self.output_file, 'w', buffering=1)
        self.create_subscription(Odometry, '/vesc/odom', self.save_waypoint, 10)
        self.get_logger().info(f'Saving waypoints to {self.output_file}')

    def save_waypoint(self, data: Odometry) -> None:
        q = data.pose.pose.orientation
        yaw = yaw_from_quaternion(q.x, q.y, q.z, q.w)
        lin = data.twist.twist.linear
        speed = math.sqrt(lin.x * lin.x + lin.y * lin.y + lin.z * lin.z)
        self._file.write(
            f'{data.pose.pose.position.x:.6f}, {data.pose.pose.position.y:.6f}, '
            f'{yaw:.6f}, {speed:.6f}, {q.w:.6f}\n'
        )

    def close(self) -> None:
        if not self._file.closed:
            self._file.close()


def main(args=None):
    rclpy.init(args=args)
    node = WaypointLoggerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
