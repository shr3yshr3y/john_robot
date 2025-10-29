#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Package Directories
    pkg_john_robot = FindPackageShare('john_robot')
    pkg_ros_gz_sim = FindPackageShare('ros_gz_sim')
    
    # Paths
    urdf_file = PathJoinSubstitution([pkg_john_robot, 'urdf', 'john_robot.urdf'])
    
    # Launch Arguments
    use_sim_time = LaunchConfiguration('use_sim_time')
    x_pose = LaunchConfiguration('x_pose')
    y_pose = LaunchConfiguration('y_pose')
    z_pose = LaunchConfiguration('z_pose')
    
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='true',
        description='Use sim time if true'
    )
    
    declare_x_position_cmd = DeclareLaunchArgument(
        name='x_pose',
        default_value='0.0',
        description='x position'
    )
    
    declare_y_position_cmd = DeclareLaunchArgument(
        name='y_pose', 
        default_value='0.0',
        description='y position'
    )
    
    declare_z_position_cmd = DeclareLaunchArgument(
        name='z_pose',
        default_value='0.1',
        description='z position'
    )
    
    # Get robot description with processed mesh paths
    pkg_john_robot_path = get_package_share_directory('john_robot')
    mesh_dir = os.path.join(pkg_john_robot_path, 'urdf', 'meshes')
    # Path to the world folder and the skeld world file
    world_dir = os.path.join(pkg_john_robot_path, 'world')
    skeld_world = os.path.join(world_dir, 'skeld.sdf')
    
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
    
    # Joint State Publisher 
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{
            'use_sim_time': use_sim_time
        }]
    )
    
    # Set Gazebo resource path (include both urdf meshes and world folder so SDF file can reference local meshes)
    urdf_path = os.path.join(pkg_john_robot_path, 'urdf')
    set_gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=urdf_path + ':' + world_dir
    )
    
    # Also set the ROS package path
    set_ros_package_path = SetEnvironmentVariable(
        name='ROS_PACKAGE_PATH', 
        value=pkg_john_robot_path + ':' + os.environ.get('ROS_PACKAGE_PATH', '')
    )
    
    # Gazebo Launch (using new Gazebo - gz sim)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py'])
        ]),
        launch_arguments={
            # Pass absolute path to the skeld world so Gazebo loads it
            'gz_args': f"-v 4 {skeld_world}"
        }.items()
    )
    
    # Spawn Robot
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-entity', 'john_robot',
            '-topic', 'robot_description',
            '-x', x_pose,
            '-y', y_pose,
            '-z', z_pose
        ],
        output='screen'
    )
    
    # ROS-Gazebo Bridge
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'
        ],
        output='screen'
    )
    
    # Create Launch Description and populate
    ld = LaunchDescription()
    
    # Declare the launch options
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_x_position_cmd)
    ld.add_action(declare_y_position_cmd)
    ld.add_action(declare_z_position_cmd)
    
    # Set environment
    ld.add_action(set_gz_resource_path)
    ld.add_action(set_ros_package_path)
    
    # Add nodes
    ld.add_action(robot_state_publisher)
    ld.add_action(joint_state_publisher)
    ld.add_action(gazebo)
    ld.add_action(bridge)
    ld.add_action(spawn_entity)
    
    return ld