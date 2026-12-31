import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def launch_setup(context, *args, **kwargs):
    desc_share = get_package_share_directory('f1tenth_description')
    sim_share = get_package_share_directory('f1tenth_sim')

    world_name = LaunchConfiguration('world').perform(context)
    headless = LaunchConfiguration('headless').perform(context).lower() == 'true'
    use_sim_time = LaunchConfiguration('use_sim_time')

    world_path = os.path.join(sim_share, 'worlds', f'{world_name}.sdf')
    gz_args = f'-r -s --headless-rendering {world_path}' if headless else f'-r {world_path}'

    existing_res = os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    new_res = os.path.dirname(desc_share)
    gz_resource_path = f'{new_res}:{existing_res}' if existing_res else new_res

    robot_description = ParameterValue(
        Command(['xacro ', os.path.join(desc_share, 'urdf', 'racecar.urdf.xacro')]),
        value_type=str,
    )

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': gz_args}.items(),
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'use_sim_time': use_sim_time}],
    )

    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=[
            '-name', 'racecar',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.05',
        ],
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='gz_bridge',
        output='screen',
        parameters=[
            {
                'config_file': os.path.join(sim_share, 'config', 'gz_bridge.yaml'),
                'use_sim_time': use_sim_time,
            }
        ],
    )

    sim_connector = Node(
        package='f1tenth_sim',
        executable='sim_connector',
        name='sim_connector_node',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', PathJoinSubstitution([sim_share, 'rviz', 'f1tenth.rviz'])],
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(LaunchConfiguration('rviz')),
    )

    return [
        SetEnvironmentVariable(name='GZ_SIM_RESOURCE_PATH', value=gz_resource_path),
        gz_sim,
        robot_state_publisher,
        spawn_entity,
        bridge,
        sim_connector,
        rviz,
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'world',
            default_value='track_porto',
            description='World name without .sdf (track_porto, track_barca, track_levine)',
        ),
        DeclareLaunchArgument(
            'headless',
            default_value='false',
            description='Run Gazebo Harmonic server without GUI',
        ),
        DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Launch RViz2',
        ),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation clock',
        ),
        OpaqueFunction(function=launch_setup),
    ])
