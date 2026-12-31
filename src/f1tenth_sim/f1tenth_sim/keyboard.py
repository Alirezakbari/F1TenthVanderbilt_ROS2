import select
import sys
import termios
import tty

import rclpy
from race_msgs.msg import DriveParam
from rclpy.node import Node


KEY_BINDINGS = {
    'w': (1.0, 0.0),
    'd': (1.0, -1.0),
    'a': (1.0, 1.0),
    's': (-1.0, 0.0),
    ' ': (0.0, 0.0),
}


def get_key(settings):
    tty.setraw(sys.stdin.fileno())
    try:
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            return sys.stdin.read(1)
        return ''
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)


class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_node')
        self.declare_parameter('speed', 1.0)
        self.declare_parameter('turn', 0.25)
        self.speed = float(self.get_parameter('speed').value)
        self.turn = float(self.get_parameter('turn').value)
        self.pub = self.create_publisher(DriveParam, '/drive_parameters', 10)

    def publish_cmd(self, x: float, th: float) -> None:
        msg = DriveParam()
        msg.velocity = float(x * self.speed)
        msg.angle = float(th * self.turn)
        self.pub.publish(msg)


def main(args=None):
    if not sys.stdin.isatty():
        print('keyboard node requires an interactive terminal (TTY).', file=sys.stderr)
        sys.exit(1)

    settings = termios.tcgetattr(sys.stdin)
    rclpy.init(args=args)
    node = KeyboardTeleop()

    print('Control F1Tenth: w (forward), s (reverse), a (forward-left), d (forward-right), space (stop), Ctrl-C (quit)')
    try:
        while rclpy.ok():
            key = get_key(settings)
            if not key:
                continue
            if key == '\x03':
                break
            if key in KEY_BINDINGS:
                x, th = KEY_BINDINGS[key]
                node.publish_cmd(x, th)
            else:
                node.publish_cmd(0.0, 0.0)
    except Exception as exc:
        node.get_logger().error(f'Keyboard error: {exc}')
    finally:
        node.publish_cmd(0.0, 0.0)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
