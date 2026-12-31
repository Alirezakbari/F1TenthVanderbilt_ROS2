<div align="center">

# 🏎️ F1TenthVanderbilt — ROS 2 Jazzy

**Native, Docker-free F1Tenth autonomous racing simulation on ROS 2 Jazzy & Gazebo Harmonic**

[![ROS 2 Jazzy](https://img.shields.io/badge/ROS%202-Jazzy-22314E?logo=ros&logoColor=white)](https://docs.ros.org/en/jazzy/)
[![Gazebo Harmonic](https://img.shields.io/badge/Gazebo-Harmonic-FF6F00?logo=gazebo&logoColor=white)](https://gazebosim.org/)
[![Ubuntu 24.04](https://img.shields.io/badge/Ubuntu-24.04%20LTS-E95420?logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![Python 3](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

*A clean, lightweight port of [verivital/F1TenthVanderbilt](https://github.com/verivital/F1TenthVanderbilt) — built for fast cloning, zero Docker friction, and standard `ros2` workflows.*

<br />

<img src="docs/media/simulator.png" alt="F1Tenth Simulator Preview" width="85%" />

<sub>Original F1TenthVanderbilt simulation & Pure Pursuit preview (ported to Gazebo Harmonic + ROS 2 Jazzy).</sub>

</div>

---

## ✨ Highlights

- **Zero Docker required** — runs natively on **Ubuntu 24.04 LTS + ROS 2 Jazzy + Gazebo Harmonic (`gz sim`)**.
- **Lightweight repo** — cleaned from **1.3 GB** (legacy ROS 1 bags) down to a fast clone.
- **Full sensor & vehicle stack** — Ackermann steering physics, 2D Hokuyo Lidar (`gpu_lidar`), IMU, ZED RGB camera, odometry, and TF.
- **3 Ready-to-race tracks** — `track_porto` (default), `track_barca`, and `track_levine`.
- **Multiple driving modes** — Keyboard teleop, autonomous **Disparity Extender** (gap following), **Pure Pursuit** with waypoint visualization, and **SLAM Toolbox**.
- **100% standard ROS 2 CLI** — just `colcon build`, `source install/setup.bash`, `ros2 launch`, and `ros2 run`.

---

## 🧭 System Architecture

```mermaid
flowchart LR
    subgraph GZ["Gazebo Harmonic (gz sim)"]
        CAR["Racecar URDF\n(Ackermann + Sensors)"]
    end

    BRIDGE["ros_gz_bridge\n(parameter_bridge)"]

    subgraph CTRL["Control & Autonomy (ROS 2 Jazzy)"]
        KB["keyboard\n(Teleop)"]
        DE["disparity_extender\n(Gap Following)"]
        PP["pure_pursuit\n(+ visualize_markers)"]
        CONN["sim_connector\n(DriveParam -> Twist)"]
    end

    SLAM["slam_toolbox\n(Online Async)"]
    RVIZ["RViz2"]

    CAR <-->|"/scan, /imu, /vesc/odom\n/tf, /camera, /pose"| BRIDGE
    BRIDGE -->|"/cmd_vel"| CAR

    BRIDGE -->|"/scan"| DE
    BRIDGE -->|"/racecar_position_gazebo"| PP
    BRIDGE -->|"/scan, /tf"| SLAM

    KB -->|"/drive_parameters"| CONN
    DE -->|"/drive_parameters"| CONN
    PP -->|"/drive_parameters"| CONN
    CONN -->|"/cmd_vel"| BRIDGE

    BRIDGE --> RVIZ
    PP -->|"/visualization_marker_array"| RVIZ
    SLAM --> RVIZ
```

---

## 🎥 Pure Pursuit Demo

<div align="center">
  <img src="docs/media/pure_pursuit.gif" alt="Pure Pursuit Demo" width="70%" />
</div>

---

## ⚡ Quick Start

### 1. Prerequisites

- **Ubuntu 24.04 LTS**
- **ROS 2 Jazzy Jalisco** installed at `/opt/ros/jazzy` ([Installation Guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html))

Install the required dependencies:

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

### 2. Clone & Build

```bash
git clone https://github.com/Alirezakbari/F1TenthVanderbilt_ROS2.git
cd F1TenthVanderbilt_ROS2
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
```

### 3. Source & Launch

In every new terminal, source ROS 2 and the workspace first:

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
```

Then launch any scenario:

| Mode | Command | Notes |
| :--- | :--- | :--- |
| 🏁 **Base Simulator** | `ros2 launch f1tenth_sim sim.launch.py` | Gazebo Harmonic + RViz2 (`track_porto`) |
| 🗺️ **Switch Track** | `ros2 launch f1tenth_sim sim.launch.py world:=track_barca` | `track_porto`, `track_barca`, `track_levine` |
| 🖥️ **No RViz2** | `ros2 launch f1tenth_sim sim.launch.py rviz:=false` | Lighter on resources |
| ⚙️ **Headless Mode** | `ros2 launch f1tenth_sim sim.launch.py headless:=true rviz:=false` | Server-only, no GUI |
| ⌨️ **Keyboard Teleop** | `ros2 run f1tenth_sim keyboard` | Run in a **second terminal** |
| 🤖 **Disparity Extender** | `ros2 launch f1tenth_sim disparity_extender.launch.py` | Autonomous gap following |
| 🎯 **Pure Pursuit** | `ros2 launch f1tenth_sim pure_pursuit.launch.py` | Waypoint tracking + RViz markers |
| 🧭 **SLAM Mapping** | `ros2 launch f1tenth_sim slam.launch.py` | Run in a **second terminal** (`slam_toolbox`) |
| 📍 **Waypoint Logger** | `ros2 run f1tenth_sim waypoint_logger` | Saves CSV to `~/f1tenth_waypoints.csv` |

### ⌨️ Keyboard Controls

| Key | Action |
| :---: | :--- |
| `w` | Forward |
| `s` | Reverse |
| `a` | Forward + Left |
| `d` | Forward + Right |
| `space` | Stop |
| `Ctrl-C` | Quit |

---

## 🏟️ Available Tracks

| Track Name | Launch Argument | Description |
| :--- | :--- | :--- |
| **Porto** *(default)* | `world:=track_porto` | Classic tight circuit (`porto_race_track.DAE`) |
| **Barca** | `world:=track_barca` | Technical racing track (`barca_track.DAE`) |
| **Levine** | `world:=track_levine` | Hallway loop with ground plane (`levine_track.dae`) |

---

## 📡 Key ROS 2 Topics

| Topic | Message Type | Direction | Description |
| :--- | :--- | :---: | :--- |
| `/scan` | `sensor_msgs/msg/LaserScan` | GZ → ROS | 2D Hokuyo lidar (1081 samples, 270°) |
| `/imu` | `sensor_msgs/msg/Imu` | GZ → ROS | 100 Hz onboard IMU |
| `/vesc/odom` | `nav_msgs/msg/Odometry` | GZ → ROS | 50 Hz Ackermann odometry |
| `/camera/zed/rgb/image_rect_color` | `sensor_msgs/msg/Image` | GZ → ROS | Front ZED RGB camera (`640×480`) |
| `/racecar_position_gazebo` | `geometry_msgs/msg/PoseStamped` | GZ → ROS | Ground-truth model pose |
| `/drive_parameters` | `race_msgs/msg/DriveParam` | ROS ↔ ROS | High-level speed & steering angle |
| `/vesc/ackermann_cmd_mux/input/teleop` | `ackermann_msgs/msg/AckermannDriveStamped` | ROS ↔ ROS | Standard Ackermann command input |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | ROS → GZ | Velocity command bridged to Gazebo |
| `/visualization_marker_array` | `visualization_msgs/msg/MarkerArray` | ROS → RViz | Waypoint spheres for Pure Pursuit |

---

## 📂 Repository Structure

```text
F1TenthVanderbilt_ROS2/
├── docs/media/                   # Preview image and Pure Pursuit GIF
├── src/
│   ├── race_msgs/                # Custom ROS 2 interfaces (DriveParam, PidInput)
│   ├── f1tenth_description/      # URDF/Xacro model, Gazebo Harmonic plugins & meshes
│   └── f1tenth_sim/
│       ├── config/               # Gazebo ↔ ROS 2 bridge config (gz_bridge.yaml)
│       ├── f1tenth_sim/          # rclpy nodes (sim_connector, keyboard, disparity_extender, pure_pursuit, ...)
│       ├── launch/               # ROS 2 launch files (sim, disparity_extender, pure_pursuit, slam)
│       ├── maps/                 # Occupancy grid maps (.pgm / .yaml)
│       ├── rviz/                 # Pre-configured RViz2 layout
│       ├── waypoints/            # CSV waypoint paths
│       └── worlds/               # Gazebo Harmonic SDF 1.9 track worlds
├── LICENSE
└── README.md
```

---

<details>
<summary><b>🛠️ Tips & Troubleshooting</b></summary>

- **Recording fresh waypoints for Pure Pursuit:** If the bundled `waypoints_1.csv` doesn't match your chosen track or racing line, launch `sim.launch.py`, run `ros2 run f1tenth_sim waypoint_logger` and `ros2 run f1tenth_sim keyboard`, drive a clean lap, and pass your file via:
  ```bash
  ros2 launch f1tenth_sim pure_pursuit.launch.py waypoint_file:=/home/$USER/f1tenth_waypoints.csv
  ```
- **Current scope:** This ROS 2 port covers simulation, teleop, Disparity Extender, Pure Pursuit, waypoint logging, and `slam_toolbox`. The legacy ROS 1 `particle_filter`/`range_libc` package and physical car drivers (`racecar-ws`) are intentionally excluded.
- **Avoid forgetting `source`:** Add this alias to `~/.bashrc` if you want faster daily startup:
  ```bash
  alias f1tenth_ws='source /opt/ros/jazzy/setup.bash && source ~/F1TenthVanderbilt_ROS2/install/setup.bash'
  ```

</details>

---

## 🙏 Credits & License

- Based on the original ROS 1 repository: **[verivital/F1TenthVanderbilt](https://github.com/verivital/F1TenthVanderbilt)** (Vanderbilt University FLASH Van team) and the UPenn `f110-fall2018-skeletons` simulator.
- Licensed under the [MIT License](LICENSE).
