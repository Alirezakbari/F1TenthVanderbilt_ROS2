import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'f1tenth_sim'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.sdf')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
        (os.path.join('share', package_name, 'waypoints'), glob('waypoints/*.csv')),
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='F1Tenth Team',
    maintainer_email='team@f1tenth.local',
    description='ROS 2 Jazzy + Gazebo Harmonic simulation and controllers for F1TenthVanderbilt.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'sim_connector = f1tenth_sim.sim_connector:main',
            'keyboard = f1tenth_sim.keyboard:main',
            'disparity_extender = f1tenth_sim.disparity_extender:main',
            'pure_pursuit = f1tenth_sim.pure_pursuit:main',
            'visualize_markers = f1tenth_sim.visualize_markers:main',
            'waypoint_logger = f1tenth_sim.waypoint_logger:main',
        ],
    },
)
