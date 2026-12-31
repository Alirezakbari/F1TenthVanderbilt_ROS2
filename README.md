# F1TenthVanderbilt — ROS 2 Jazzy + Gazebo Harmonic

A native, Docker-free **ROS 2 Jazzy** and **Gazebo Harmonic (`gz sim`)** port of the [verivital/F1TenthVanderbilt](https://github.com/verivital/F1TenthVanderbilt) simulation stack.

## Prerequisites

- **Ubuntu 24.04 LTS**
- **ROS 2 Jazzy Jalisco** installed at `/opt/ros/jazzy` ([Install guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html))

Install the required packages:

```bash
sudo apt-get update
sudo apt-get install -y \
  ros-jazzy-ros-gz \
  ros-jazzy-ackermann-msgs \
  ros-jazzy-slam-toolbox \
  ros-jazzy-xacro \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-rviz2 \
  python3-numpy \
  python3-colcon-common-extensions
```

## Build

```bash
git clone https://github.com/Alirezakbari/F1TenthVanderbilt_ROS2.git F1TenthVanderbilt_ROS2
cd F1TenthVanderbilt_ROS2
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
```

## Run

In every new terminal, source ROS 2 and the workspace first:

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
```

| Goal | Command |
| :--- | :--- |
| Launch simulator (Gazebo + RViz2) | `ros2 launch f1tenth_sim sim.launch.py` |
| Launch simulator on another track | `ros2 launch f1tenth_sim sim.launch.py world:=track_barca` |
| Launch without RViz2 | `ros2 launch f1tenth_sim sim.launch.py rviz:=false` |
| Launch headless (no Gazebo GUI) | `ros2 launch f1tenth_sim sim.launch.py headless:=true rviz:=false` |
| Keyboard teleop *(second terminal)* | `ros2 run f1tenth_sim keyboard` |
| Autonomous Disparity Extender | `ros2 launch f1tenth_sim disparity_extender.launch.py` |
| Autonomous Pure Pursuit + markers | `ros2 launch f1tenth_sim pure_pursuit.launch.py` |
| SLAM (`slam_toolbox`) *(second terminal)* | `ros2 launch f1tenth_sim slam.launch.py` |
| Record waypoints to `~/f1tenth_waypoints.csv` | `ros2 run f1tenth_sim waypoint_logger` |

Keyboard controls: `w` (forward), `s` (reverse), `a` (forward-left), `d` (forward-right), `space` (stop), `Ctrl-C` (quit).

## Available Tracks

- `track_porto` (default)
- `track_barca`
- `track_levine`

## Repository Layout

- `src/race_msgs/` — Custom ROS 2 messages (`DriveParam.msg`, `PidInput.msg`)
- `src/f1tenth_description/` — URDF/Xacro robot model, Gazebo Harmonic plugins, and meshes
- `src/f1tenth_sim/` — SDF worlds, Gazebo-ROS bridge config, RViz2 config, waypoints, maps, launch files, and Python nodes (`rclpy`)

## Key Topics

| Topic | Type | Description |
| :--- | :--- | :--- |
| `/scan` | `sensor_msgs/msg/LaserScan` | 2D Hokuyo lidar scan (1081 samples, 270°) |
| `/imu` | `sensor_msgs/msg/Imu` | Onboard IMU data |
| `/vesc/odom` | `nav_msgs/msg/Odometry` | Vehicle odometry |
| `/drive_parameters` | `race_msgs/msg/DriveParam` | High-level speed & steering commands |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Bridged velocity command to Gazebo |
| `/camera/zed/rgb/image_rect_color` | `sensor_msgs/msg/Image` | Front ZED camera RGB image |
| `/racecar_position_gazebo` | `geometry_msgs/msg/PoseStamped` | Ground-truth model pose from Gazebo |

## Notes & Current Scope

- This port covers simulation, keyboard teleop, Disparity Extender, Pure Pursuit, waypoint logging, and `slam_toolbox`.
- The legacy ROS 1 `particle_filter`/`range_libc` package and physical car drivers (`racecar-ws`) are not included in this ROS 2 workspace.
- If the bundled `waypoints_1.csv` does not align with your desired track/line, drive a lap with `ros2 run f1tenth_sim waypoint_logger` to record a fresh CSV.

## Credits

Based on the original ROS 1 repository: [verivital/F1TenthVanderbilt](https://github.com/verivital/F1TenthVanderbilt).
