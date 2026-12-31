import csv
import os

import rclpy
from ament_index_python.packages import get_package_share_directory
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray


class VisualizeMarkersNode(Node):
    def __init__(self):
        super().__init__('visualize_markers_node')
        self.declare_parameter('waypoint_file', 'waypoints_1.csv')
        self.declare_parameter('frame_id', 'odom')
        waypoint_file = str(self.get_parameter('waypoint_file').value)
        self.frame_id = str(self.get_parameter('frame_id').value)

        if os.path.isabs(waypoint_file):
            filename = waypoint_file
        else:
            filename = os.path.join(
                get_package_share_directory('f1tenth_sim'), 'waypoints', waypoint_file
            )

        self.path_points = []
        with open(filename, newline='') as f:
            for row in csv.reader(f):
                if len(row) >= 2:
                    self.path_points.append((float(row[0]), float(row[1])))

        self.pub = self.create_publisher(MarkerArray, '/visualization_marker_array', 10)
        self.timer = self.create_timer(2.0, self.publish_markers)
        self.publish_markers()

    def publish_markers(self) -> None:
        marker_array = MarkerArray()
        stamp = self.get_clock().now().to_msg()
        marker_id = 0
        for i, (x, y) in enumerate(self.path_points):
            if i % 2 != 0:
                continue
            marker = Marker()
            marker.header.frame_id = self.frame_id
            marker.header.stamp = stamp
            marker.id = marker_id
            marker_id += 1
            marker.type = Marker.SPHERE
            marker.action = Marker.ADD
            marker.scale.x = 0.1
            marker.scale.y = 0.1
            marker.scale.z = 0.1
            marker.color.a = 1.0
            marker.color.r = 1.0
            marker.color.g = 1.0
            marker.color.b = 0.0
            marker.pose.orientation.w = 1.0
            marker.pose.position.x = x
            marker.pose.position.y = y
            marker.pose.position.z = 0.0
            marker_array.markers.append(marker)
        self.pub.publish(marker_array)


def main(args=None):
    rclpy.init(args=args)
    node = VisualizeMarkersNode()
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
