import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    sim_share = get_package_share_directory('f1tenth_sim')

    world = LaunchConfiguration('world')
    headless = LaunchConfiguration('headless')
    rviz = LaunchConfiguration('rviz')
    use_sim_time = LaunchConfiguration('use_sim_time')
    waypoint_file = LaunchConfiguration('waypoint_file')

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='track_porto'),
        DeclareLaunchArgument('headless', default_value='false'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('waypoint_file', default_value='waypoints_1.csv'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(sim_share, 'launch', 'sim.launch.py')),
            launch_arguments={
                'world': world,
                'headless': headless,
                'rviz': rviz,
                'use_sim_time': use_sim_time,
            }.items(),
        ),
        Node(
            package='f1tenth_sim',
            executable='pure_pursuit',
            name='pure_pursuit_node',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time, 'waypoint_file': waypoint_file}],
        ),
        Node(
            package='f1tenth_sim',
            executable='visualize_markers',
            name='visualize_markers_node',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time, 'waypoint_file': waypoint_file}],
        ),
    ])
