<div align="center">

# 🏎️ F1TenthVanderbilt — ROS 2 Jazzy Simulator

**A clean, simulation-only migration of [verivital/F1TenthVanderbilt](https://github.com/verivital/F1TenthVanderbilt) from ROS 1 Kinetic to native ROS 2 Jazzy & Gazebo Harmonic**

[![ROS 2 Jazzy](https://img.shields.io/badge/ROS%202-Jazzy-22314E?logo=ros&logoColor=white)](https://docs.ros.org/en/jazzy/)
[![Gazebo Harmonic](https://img.shields.io/badge/Gazebo-Harmonic-FF6F00?logo=gazebo&logoColor=white)](https://gazebosim.org/)
[![Ubuntu 24.04](https://img.shields.io/badge/Ubuntu-24.04%20LTS-E95420?logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![Python 3](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

<br />

<img src="docs/media/gazebo_harmonic_sim.gif" alt="F1Tenth Gazebo Harmonic Simulation" width="80%" />

<sub>Live recording of the migrated F1Tenth car running on <code>track_barca</code> inside Gazebo Harmonic with live ZED RGB camera and Hokuyo 2D Lidar feeds.</sub>

</div>

---

## 📌 Origin & What Changed

This repository is migrated from **[verivital/F1TenthVanderbilt](https://github.com/verivital/F1TenthVanderbilt)** (originally built for **ROS 1 Kinetic + Gazebo 7 + Docker**).

**Key changes in this repo:**
- **Migrated to native ROS 2 Jazzy + Gazebo Harmonic (`gz sim`)** — no Docker required, works directly on Ubuntu 24.04 LTS.
- **Simulation-only base** — all legacy racing/autonomy algorithms (`disparity_extender`, `pure_pursuit`, `particle_filter`, `range_libc`, `hector_slam`, `wall_following`, waypoints, maps) and hardware drivers (`racecar-ws`) have been removed so the team has a clean starting point to build and test their own algorithms.
- **Lightweight repository** — trimmed from **1.3 GB** (old ROS 1 bag files) down to a few megabytes of core simulation assets.
- **Full sensor & vehicle stack preserved** — Ackermann steering physics, 2D Hokuyo Lidar (`gpu_lidar`), IMU, ZED RGB camera, odometry, TF, keyboard teleop, and RViz2 config across 3 tracks (`track_porto`, `track_barca`, `track_levine`).

---

## 🧭 System Architecture

```mermaid
flowchart LR
    subgraph GZ["Gazebo Harmonic (gz sim)"]
        CAR["Racecar URDF\n(Ackermann + Sensors)"]
    end

    BRIDGE["ros_gz_bridge\n(parameter_bridge)"]

    subgraph ROS2["ROS 2 Jazzy Simulator Nodes"]
        KB["keyboard\n(Teleop)"]
        CONN["sim_connector\n(DriveParam -> Twist)"]
    end

    RVIZ["RViz2"]

    CAR <-->|"/scan, /imu, /vesc/odom\n/tf, /camera, /pose"| BRIDGE
    BRIDGE -->|"/cmd_vel"| CAR

    KB -->|"/drive_parameters"| CONN
    CONN -->|"/cmd_vel"| BRIDGE

    BRIDGE --> RVIZ
```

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
  ros-jazzy-xacro \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-rviz2 \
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

| Mode | Command | Notes |
| :--- | :--- | :--- |
| 🏁 **Launch Simulator** | `ros2 launch f1tenth_sim sim.launch.py` | Gazebo Harmonic + RViz2 (`track_porto`) |
| 🗺️ **Switch Track** | `ros2 launch f1tenth_sim sim.launch.py world:=track_barca` | `track_porto`, `track_barca`, `track_levine` |
| 🖥️ **No RViz2** | `ros2 launch f1tenth_sim sim.launch.py rviz:=false` | Lighter on resources |
| ⚙️ **Headless Mode** | `ros2 launch f1tenth_sim sim.launch.py headless:=true rviz:=false` | Server-only, no GUI |
| ⌨️ **Keyboard Teleop** | `ros2 run f1tenth_sim keyboard` | Run in a **second terminal** |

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

---

## 📂 Repository Structure

```text
F1TenthVanderbilt_ROS2/
├── docs/media/
│   └── gazebo_harmonic_sim.gif   # Live Gazebo Harmonic preview GIF
├── src/
│   ├── race_msgs/                # Custom ROS 2 interfaces (DriveParam, PidInput)
│   ├── f1tenth_description/      # URDF/Xacro model, Gazebo Harmonic plugins & meshes
│   └── f1tenth_sim/
│       ├── config/               # Gazebo ↔ ROS 2 bridge config (gz_bridge.yaml)
│       ├── f1tenth_sim/          # rclpy nodes (sim_connector, keyboard)
│       ├── launch/               # Simulator launch file (sim.launch.py)
│       ├── rviz/                 # Pre-configured RViz2 layout
│       └── worlds/               # Gazebo Harmonic SDF 1.9 track worlds
├── LICENSE
└── README.md
```

---

## 🙏 Credits & License

- Original ROS 1 repository: **[verivital/F1TenthVanderbilt](https://github.com/verivital/F1TenthVanderbilt)** (Vanderbilt University FLASH Van team) and UPenn's `f110-fall2018-skeletons`.
- Licensed under the [MIT License](LICENSE).
