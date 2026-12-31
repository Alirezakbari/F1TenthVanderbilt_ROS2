import math

import numpy as np
import rclpy
from race_msgs.msg import DriveParam
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan


class DisparityExtenderNode(Node):
    def __init__(self):
        super().__init__('disparity_extender')
        self.car_width = 0.50
        self.disparity_threshold = 0.3
        self.turn_clearance = 0.25
        self.min_speed = 0.37
        self.max_speed = 3.5
        self.absolute_max_speed = 6.0
        self.absolute_max_distance = 6.0
        self.coefficient_of_friction = 0.62
        self.wheelbase_width = 0.328
        self.gravity = 9.81998

        self.declare_parameter('constant_speed', 1.0)
        self.constant_speed = float(self.get_parameter('constant_speed').value)

        self.pub_drive_param = self.create_publisher(DriveParam, '/drive_parameters', 5)
        self.create_subscription(
            LaserScan, '/scan', self.lidar_callback, qos_profile_sensor_data
        )
        self.get_logger().info('Disparity extender node started.')

    def lidar_callback(self, data: LaserScan) -> None:
        n = len(data.ranges)
        if n < 3:
            return

        range_max = float(data.range_max) if math.isfinite(data.range_max) and data.range_max > 0.0 else 10.0
        raw_ranges = np.array(data.ranges, dtype=float, copy=True)
        raw_ranges[~np.isfinite(raw_ranges)] = range_max - 0.1
        raw_ranges = np.clip(raw_ranges, 0.0, range_max - 0.1)

        angle_inc = float(data.angle_increment) if data.angle_increment != 0.0 else (0.25 * math.pi / 180.0)
        angle_min = float(data.angle_min)
        angles = angle_min + np.arange(n) * angle_inc

        front_mask = (angles >= -math.pi / 2.0) & (angles <= math.pi / 2.0)
        front_indices = np.where(front_mask)[0]
        if len(front_indices) < 2:
            return
        start_idx = int(front_indices[0])
        end_idx = int(front_indices[-1])
        center_idx = int(np.argmin(np.abs(angles)))

        limited_ranges = np.zeros_like(raw_ranges)
        limited_ranges[start_idx : end_idx + 1] = raw_ranges[start_idx : end_idx + 1]

        disparities = self.find_disparities(limited_ranges, start_idx, end_idx, self.disparity_threshold)
        new_ranges = self.extend_disparities(
            limited_ranges, disparities, self.car_width, start_idx, end_idx, abs(angle_inc)
        )

        max_value = float(np.max(new_ranges[start_idx : end_idx + 1]))
        target_distances = np.where(new_ranges[start_idx : end_idx + 1] >= max_value)[0] + start_idx
        driving_idx = int(self.calculate_target_distance(target_distances))

        driving_angle = float(angles[driving_idx])
        thresholded_angle = self.threshold_angle(driving_angle)

        behind_right = raw_ranges[:start_idx]
        behind_left = raw_ranges[end_idx + 1 :]
        thresholded_angle = self.adjust_turning_for_safety(behind_left, behind_right, thresholded_angle)

        velocity = self.calculate_min_turning_radius(thresholded_angle)
        velocity = self.threshold_speed(velocity, float(new_ranges[driving_idx]), float(new_ranges[center_idx]))
        self.publish_speed_and_angle(thresholded_angle, velocity)

    def threshold_speed(self, velocity: float, forward_distance: float, straight_ahead_distance: float) -> float:
        max_distance = 3.0
        if straight_ahead_distance > self.absolute_max_distance:
            velocity = self.absolute_max_speed
        elif straight_ahead_distance > max_distance:
            pass
        elif forward_distance < 0.25:
            velocity = -0.5
        else:
            velocity = (straight_ahead_distance / max_distance) * velocity
        if velocity < self.min_speed:
            velocity = self.min_speed
        return velocity

    def adjust_turning_for_safety(
        self, left_distances: np.ndarray, right_distances: np.ndarray, angle: float
    ) -> float:
        min_left = float(np.min(left_distances)) if len(left_distances) > 0 else float('inf')
        min_right = float(np.min(right_distances)) if len(right_distances) > 0 else float('inf')

        if min_left <= self.turn_clearance and angle > 0.0:
            self.get_logger().warning(f'Too Close Left: {min_left:.2f}', throttle_duration_sec=1.0)
            return 0.0
        if min_right <= self.turn_clearance and angle < 0.0:
            self.get_logger().warning(f'Too Close Right: {min_right:.2f}', throttle_duration_sec=1.0)
            return 0.0
        return angle

    def calculate_min_turning_radius(self, angle: float) -> float:
        angle = abs(angle)
        if angle < 0.0872665:
            return self.max_speed
        turning_radius = self.wheelbase_width / math.sin(angle)
        maximum_velocity = math.sqrt(self.coefficient_of_friction * self.gravity * turning_radius)
        if maximum_velocity < self.max_speed:
            return maximum_velocity * (maximum_velocity / self.max_speed)
        return 4.0

    def publish_speed_and_angle(self, angle: float, speed: float) -> None:
        msg = DriveParam()
        msg.angle = float(angle)
        msg.velocity = float(self.constant_speed if self.constant_speed > 0.0 else speed)
        self.pub_drive_param.publish(msg)

    @staticmethod
    def threshold_angle(angle: float) -> float:
        max_angle_radians = 35.0 * (math.pi / 180.0)
        return float(max(-max_angle_radians, min(max_angle_radians, angle)))

    @staticmethod
    def calculate_target_distance(arr: np.ndarray) -> int:
        if len(arr) == 1:
            return int(arr[0])
        return int(arr[len(arr) // 2])

    @staticmethod
    def find_disparities(arr: np.ndarray, start_idx: int, end_idx: int, threshold: float):
        return [i for i in range(start_idx, end_idx) if abs(arr[i] - arr[i + 1]) >= threshold]

    @staticmethod
    def calculate_samples_based_on_arc_length(distance: float, car_width: float, angle_step: float) -> int:
        if distance <= 1e-4 or angle_step <= 0.0:
            return 0
        arc_length = angle_step * distance
        return int(math.ceil(car_width / arc_length))

    def extend_disparities(
        self,
        arr: np.ndarray,
        disparity_indices,
        car_width: float,
        start_idx: int,
        end_idx: int,
        angle_step: float,
    ) -> np.ndarray:
        ranges = np.copy(arr)
        for i in disparity_indices:
            value1 = ranges[i]
            value2 = ranges[i + 1]
            if value1 < value2:
                nearer_value = value1
                nearer_index = i
                extend_positive = True
            else:
                nearer_value = value2
                nearer_index = i + 1
                extend_positive = False

            samples_to_extend = self.calculate_samples_based_on_arc_length(
                float(nearer_value), car_width, angle_step
            )
            current_index = nearer_index
            for _ in range(samples_to_extend):
                if current_index < start_idx or current_index > end_idx:
                    break
                if ranges[current_index] > nearer_value:
                    ranges[current_index] = nearer_value
                current_index += 1 if extend_positive else -1
        return ranges


def main(args=None):
    rclpy.init(args=args)
    node = DisparityExtenderNode()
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
