import math

import rclpy
from ackermann_msgs.msg import AckermannDriveStamped
from geometry_msgs.msg import Twist
from race_msgs.msg import DriveParam
from rclpy.node import Node


WHEELBASE = 0.325
MAX_STEERING_ANGLE = 0.4189


class SimConnector(Node):
    def __init__(self):
        super().__init__('sim_connector_node')
        self.declare_parameter('wheelbase', WHEELBASE)
        self.declare_parameter('max_steering_angle', MAX_STEERING_ANGLE)
        self.wheelbase = float(self.get_parameter('wheelbase').value)
        self.max_steering_angle = float(self.get_parameter('max_steering_angle').value)

        self.ackermann_pub = self.create_publisher(
            AckermannDriveStamped, '/vesc/ackermann_cmd_mux/input/teleop', 10
        )
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.create_subscription(DriveParam, '/drive_parameters', self.drive_param_cb, 10)
        self.create_subscription(
            AckermannDriveStamped,
            '/vesc/ackermann_cmd_mux/input/teleop',
            self.ackermann_cb,
            10,
        )

    def drive_param_cb(self, data: DriveParam) -> None:
        msg = AckermannDriveStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'
        msg.drive.speed = float(data.velocity)
        msg.drive.acceleration = 1.0
        msg.drive.jerk = 1.0
        msg.drive.steering_angle = float(data.angle)
        msg.drive.steering_angle_velocity = 1.0
        self.ackermann_pub.publish(msg)

    def ackermann_cb(self, data: AckermannDriveStamped) -> None:
        speed = float(data.drive.speed)
        angle = max(
            -self.max_steering_angle,
            min(self.max_steering_angle, float(data.drive.steering_angle)),
        )
        twist = Twist()
        twist.linear.x = speed
        twist.angular.z = speed * math.tan(angle) / self.wheelbase
        self.cmd_vel_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = SimConnector()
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
