# John Robot Package

This ROS2 Jazzy package provides functionality to spawn the John robot in Gazebo simulation and visualize it in RViz.

## Package Structure

```
john_robot/
├── CMakeLists.txt          # Build configuration
├── package.xml             # Package manifest
├── config/                 # Configuration files
│   └── john_robot_rviz.rviz # RViz configuration
├── launch/                 # Launch files
│   ├── gazebo_launch.py   # Gazebo simulation launch
│   └── rviz_launch.py     # RViz visualization launch
└── urdf/                  # Robot description files
    ├── John.urdf          # Main URDF file
    └── meshes/            # STL mesh files
        ├── *.stl          # Visual meshes
        └── col_*.stl      # Collision meshes
```

## Features

- **Complete Robot Model**: Includes base_link, caster wheel, left/right wheels, and Lidar assembly
- **Gazebo Integration**: Spawn robot in Gazebo with physics simulation
- **RViz Visualization**: View robot model, TF frames, and collision/visual meshes
- **Joint Control**: Interactive joint control via joint_state_publisher_gui

## Usage

### 1. Build the Package

```bash
cd ~/ros2_ws
colcon build --packages-select john_robot
source install/setup.bash
```

### 2. Launch Options

#### Launch Gazebo Simulation
```bash
ros2 launch john_robot gazebo_launch.py
```

Optional parameters:
- `x_pose:=0.0` - X position (default: 0.0)
- `y_pose:=0.0` - Y position (default: 0.0) 
- `z_pose:=0.1` - Z position (default: 0.1)
- `use_sim_time:=true` - Use simulation time (default: true)

#### Launch RViz Visualization
```bash
ros2 launch john_robot rviz_launch.py
```

Optional parameters:
- `use_sim_time:=false` - Use simulation time (default: false)
- `use_gui:=true` - Enable joint state publisher GUI (default: true)

### 3. Robot Components

The John robot includes:

- **Base Link**: Main robot body with inertial properties
- **Caster Wheel**: Passive front wheel for stability 
- **Left/Right Wheels**: Continuous rotation wheels for driving
- **Lidar Assembly**: Sensor mount on top of robot

### 4. TF Tree

The robot's TF tree structure:
```
base_link
├── caster_wheel
├── left_wheel  
├── right_wheel
└── Lidar_assessembly
```
### 5. Visual Studio (error debugging)

Sometimes when running through visual studio code, the program exits with code 127. This is due to visual studio setting a path enviroment variable called GTK_PATH. Simply unset this variable with the command:

```bash
unset GTK_PATH
```

## Dependencies

- ROS2 Jazzy
- Gazebo
- RViz2
- robot_state_publisher
- joint_state_publisher
- joint_state_publisher_gui

## This package automatically creates:
- Robot state publisher for TF broadcasting
- Joint state publisher for joint control
- Gazebo spawn entity for simulation
- RViz configuration with robot model display
- TF visualization in RViz
