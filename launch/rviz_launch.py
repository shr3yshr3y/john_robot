#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Package Directories
    pkg_john_robot = FindPackageShare('john_robot')
    
    # Paths
    urdf_file = PathJoinSubstitution([pkg_john_robot, 'urdf', 'john_robot.urdf'])
    rviz_config_file = PathJoinSubstitution([pkg_john_robot, 'config', 'john_robot_rviz.rviz'])

    # Launch Arguments
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_gui = LaunchConfiguration('use_gui')
    
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='false',
        description='Use sim time if true'
    )
    
    declare_use_gui_cmd = DeclareLaunchArgument(
        name='use_gui',
        default_value='true',
        description='Flag to enable joint_state_publisher_gui'
    )
    
    # Get robot description with processed mesh paths
    pkg_john_robot_path = get_package_share_directory('john_robot')
    mesh_dir = os.path.join(pkg_john_robot_path, 'urdf', 'meshes')
    
    # Process URDF to replace mesh paths with absolute file URIs
    def process_urdf_content():
        with open(os.path.join(pkg_john_robot_path, 'urdf', 'john_robot.urdf'), 'r') as f:
            content = f.read()  
        
        # Replace relative mesh paths with absolute file URIs
        content = content.replace('meshes/base_link.stl', f'file://{mesh_dir}/base_link.stl')
        content = content.replace('meshes/col_base_link.stl', f'file://{mesh_dir}/col_base_link.stl')
        content = content.replace('meshes/caster_wheel.stl', f'file://{mesh_dir}/caster_wheel.stl')
        content = content.replace('meshes/col_caster_wheel.stl', f'file://{mesh_dir}/col_caster_wheel.stl')
        content = content.replace('meshes/left_wheel.stl', f'file://{mesh_dir}/left_wheel.stl')
        content = content.replace('meshes/col_left_wheel.stl', f'file://{mesh_dir}/col_left_wheel.stl')
        content = content.replace('meshes/right_wheel.stl', f'file://{mesh_dir}/right_wheel.stl')
        content = content.replace('meshes/col_right_wheel.stl', f'file://{mesh_dir}/col_right_wheel.stl')
        content = content.replace('meshes/Lidar_assessembly.stl', f'file://{mesh_dir}/Lidar_assessembly.stl')
        content = content.replace('meshes/col_lidar.stl', f'file://{mesh_dir}/col_lidar.stl')
        
        return content
    
    robot_description = process_urdf_content()
    
    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_description': robot_description
        }]
    )
    
    # Joint State Publisher GUI (for manual joint control)
    joint_state_publisher_gui = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        condition=IfCondition(use_gui),
        parameters=[{
            'use_sim_time': use_sim_time
        }]
    )
    
    # Joint State Publisher (fallback if no GUI)
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        condition=UnlessCondition(use_gui),
        parameters=[{
            'use_sim_time': use_sim_time
        }]
    )
    
    # RViz2
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[{
            'use_sim_time': use_sim_time
        }]
    )
    
    # Create Launch Description and populate
    ld = LaunchDescription()
    
    # Declare the launch options
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_use_gui_cmd)
    
    # Add nodes
    ld.add_action(robot_state_publisher)
    ld.add_action(joint_state_publisher_gui)
    ld.add_action(joint_state_publisher)
    ld.add_action(rviz2)
    
    return ld