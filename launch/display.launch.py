"""Show the engineer URDF in RViz with sliders for its movable joints."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('engineer_description')
    with open(os.path.join(share, 'urdf', 'engineer.urdf')) as f:
        robot_description = f.read()

    gui = LaunchConfiguration('gui')
    return LaunchDescription([
        DeclareLaunchArgument(
            'gui', default_value='true',
            description='joint_state_publisher_gui sliders; false publishes zeros headless'),
        DeclareLaunchArgument(
            'rviz', default_value='true', description='Start RViz'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': robot_description}], output='screen'),
        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui',
             condition=IfCondition(gui)),
        Node(package='joint_state_publisher', executable='joint_state_publisher',
             condition=UnlessCondition(gui)),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(share, 'rviz', 'engineer.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
