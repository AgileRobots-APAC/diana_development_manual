# Gazebo Simulation

Package name: `diana_gazebo_bringup`

## Installation

See [Development Setup](../development.md). Gazebo simulation also needs the runtime dependencies that `diana_gazebo_bringup` declares in its `package.xml`, mainly `ros_gz`, `sdformat_urdf`, `joint_state_publisher_gui`, `gz_ros2_control`, `ros2controlcli`, `joint_trajectory_controller`, `joint_state_broadcaster`, plus `diana_gazebo_hardware`, `diana_description`, `diana_hardware` and `diana_example_controllers`. `rosdep install` installs the apt part of them.

The `with_sensors:=true` option of the dual-arm simulation additionally uses `franka_vision_and_manipulation_kit`, `robotiq_description`, `zed_description` and `realsense2_description`; these packages are not listed in `package.xml`. Of them, only `zed_description` is imported by `dependency.repos`; make sure the others are available in your workspace.

## Package Overview

`diana_gazebo_bringup` lives under the `diana_gazebo/` directory of the source tree and, together with `diana_gazebo_hardware`, forms the Gazebo simulation support of the Jazzy branch (`package.xml` description: "Launch files, worlds, urdf-xacro and config assets for running Diana robots in Gazebo", current version `3.4.1`). It provides:

- `launch/`: `visualize_diana_robot.launch.py` (model visualization), `gazebo_diana_arm_example_controller.launch.py` (single-arm simulation with an example controller) and `gazebo_diana_duo_example_controller.launch.py` (dual-arm simulation with an example controller).
- `config/`: the per-robot-type single-arm files `diana3_gazebo_controllers.yaml`, `diana7_gazebo_controllers.yaml` and `diana7g2_gazebo_controllers.yaml`, and the dual-arm files `controllers.yaml` and `duo_trajectory_controllers.yaml`.
- `urdf/`: the single-arm entry `diana.gazebo.urdf.xacro`, the dual-arm entries `diana_duo.gazebo.urdf.xacro` and `diana_duo_with_sensors.gazebo.urdf.xacro`, and the `diana_gazebo_hardware_plugins.xacro`, `diana_duo.ros2_control.xacro`, `diana_gazebo_contact_properties.xacro` and `sensors.xacro` they include.
- `worlds/`: `robot_with_sensors.sdf` and `sensor_demo_world.sdf`.
- `rviz/`: `diana.visualize.rviz` and `diana_duo.visualize.rviz`.

The launch files start Gazebo Sim through `gz_sim.launch.py` of `ros_gz_sim`, spawn the robot from the `/robot_description` topic with `ros_gz_sim create`, bridge `/clock` with the `parameter_bridge` of `ros_gz_bridge`, and start `robot_state_publisher` (with `use_sim_time` set to `true`), the controllers and RViz. Before that they set `GZ_SIM_RESOURCE_PATH` to the parent of the directory that holds `diana_description`. The robot model comes from `diana_description`, imported through the `dependency.repos` file in the source tree, see [Development Setup](../development.md).

```{note}
Gazebo uses a simulated hardware interface, not the hardware interface of the real robot. With `gazebo_effort` set to `true` the `diana_gazebo_hardware` plugin is used, otherwise `gz_ros2_control/GazeboSimSystem`; see the section `diana_gazebo_hardware` below.
```

## Usage

### Model Visualization

```bash
ros2 launch diana_gazebo_bringup visualize_diana_robot.launch.py robot_type:=diana7g2
```

This file starts Gazebo (`empty.sdf -r`, fixed in the file), `robot_state_publisher` (using `robots/<robot_type>/<robot_type>.urdf.xacro` of `diana_description` with `robot_type`, `hand`, `ee_id` and `gazebo:=true`), spawns the robot, bridges `/clock`, and starts RViz (`rviz/diana.visualize.rviz`, fixed frame `world`) and `joint_state_publisher` (30 Hz). The generated model has no `ros2_control` description, so no controller is loaded.

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana3` (pass explicitly) | `diana3`, `diana7` or `diana7g2`, matching your robot type |
| `namespace` | empty | Namespace of the spawn node, RViz and `joint_state_publisher` |
| `load_gripper` | `false` | A leftover inherited from franka_ros2 that can only be `false` (`true` is not supported); passed to xacro as `hand`; see [Gripper Is Not Supported](../../overview.md) |
| `diana_hand` | `diana_hand` | End-effector ID (passed to xacro as `ee_id`) |

### Single-Arm Simulation with an Example Controller

```bash
ros2 launch diana_gazebo_bringup gazebo_diana_arm_example_controller.launch.py \
  robot_type:=diana7g2 controller:=joint_impedance_example_controller
```

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana3` (pass explicitly) | `diana3`, `diana7` or `diana7g2`, matching your robot type |
| `controller` | `gravity_compensation_example_controller` | Name of the controller to start, taken from [diana_example_controllers](diana_example_controllers.md); it must be declared in `<robot_type>_gazebo_controllers.yaml` of that robot type |
| `namespace` | empty | Namespace of the spawn node and RViz |
| `load_gripper` | `false` | A leftover inherited from franka_ros2 that can only be `false` (`true` is not supported); passed to xacro as `hand`; see [Gripper Is Not Supported](../../overview.md) |
| `diana_hand` | `diana_hand` | End-effector ID (passed to xacro as `ee_id`) |
| `gz_args` | `-r empty.sdf` | Gazebo arguments forwarded to `gz_sim.launch.py` |
| `rviz` | `true` | Whether to start RViz (`rviz/diana.visualize.rviz`, fixed frame `world`) |
| `gazebo_effort` | `true` | Whether to add `effort` to the command interfaces; when `true` the `diana_gazebo_hardware` plugin is used |

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-gazebo-bringup.webm" type="video/webm">
</video>
```

The recording above shows the result of the command above: `diana7g2` running `joint_impedance_example_controller` in Gazebo.

What this launch file does:

1. Sets `GZ_SIM_RESOURCE_PATH`, starts Gazebo with `gz_args` and bridges `/clock`.
2. Generates the robot description from `urdf/diana.gazebo.urdf.xacro` (passing `robot_type`, `hand`, `ee_id` and `gazebo_effort`) and publishes it with `robot_state_publisher`; if a parent launch file passes `diana_gazebo_description_xml`, that description is used directly.
3. Once the spawn process has exited, starts `joint_state_broadcaster` and the selected controller with a single `controller_manager spawner` (`--controller-manager /controller_manager`, `--controller-manager-timeout 60`), with parameters taken from `config/<robot_type>_gazebo_controllers.yaml`.

```{important}
`controller` must be a name declared in the controller file of the robot type, see the section "Controller Configuration".
```

### Dual-Arm Simulation with an Example Controller

```bash
ros2 launch diana_gazebo_bringup gazebo_diana_duo_example_controller.launch.py robot_type:=diana7g2
```

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana7` | Model shared by both arms: `diana3`, `diana7` or `diana7g2` |
| `left_robot_type`, `right_robot_type` | empty | Models of the left and right arm; when empty, `robot_type` is used. The two arms may be of different models |
| `namespace` | empty | Must be empty or `/`; the dual-arm simulation requires the root namespace |
| `load_gripper` | `false` | A leftover inherited from franka_ros2 that can only be `false` (`true` is not supported); passed to xacro as `hand`; see [Gripper Is Not Supported](../../overview.md) |
| `diana_hand` | `diana_hand` | End-effector ID (passed to xacro as `ee_id`) |
| `with_sensors` | `false` | When `true`, uses the model with the Vision and Manipulation Kit sensors, `diana_duo_with_sensors.gazebo.urdf.xacro`. In this mode both arms are fixed to `diana7` in that file (`left_robot_type`/`right_robot_type` do not change the sensor model) and the hand is forced off |
| `world` | empty | SDF world file name under `worlds/` (such as `sensor_demo_world.sdf`); when empty, `robot_with_sensors.sdf` is used if `with_sensors` is `true`, otherwise `empty.sdf` |
| `gz_args` | `-r` | Gazebo arguments appended after the world file and forwarded to `gz_sim.launch.py` |
| `rviz` | `true` | Whether to start RViz (`rviz/diana_duo.visualize.rviz`, fixed frame `world`) |
| `gazebo_effort` | `true` | Whether to add `effort` to the command interfaces; when `true` the `diana_gazebo_hardware` plugin is used |
| `controller_mode` | `impedance` | `impedance` or `trajectory`, see below |
| `diana_gazebo_description_xml` | empty | Optional shared robot description, passed by parent launch files such as `moveit_duo_gazebo.launch.py` |

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-gazebo-duo.webm" type="video/webm">
</video>
```

The recording above shows the result of the command above: the `diana7g2` dual-arm model in Gazebo with the default `controller_mode` (`impedance`).

What this launch file does:

1. Validates the namespace and the robot types, sets `GZ_SIM_RESOURCE_PATH` (adding the sensor description packages above when `with_sensors` is `true`), starts Gazebo and bridges `/clock`; with `with_sensors` set to `true` it also bridges the `image_raw` and `camera_info` topics of `/left_wrist_camera`, `/right_wrist_camera` and `/head_camera`.
2. Generates and publishes the dual-arm description from `urdf/diana_duo.gazebo.urdf.xacro` (or the variant with sensors) and spawns the robot at `z = 0.05`.
3. Uses `ros2 topic pub` to publish `data: false` as `std_msgs/msg/Bool` on `/collision_detected` at 10 Hz with `best_effort` reliability (process name `gazebo_collision_detected_stub`), as a simulation-only compatibility stand-in for the dual-arm impedance example; it performs no collision detection and must not be used on real hardware.
4. After a successful spawn, starts `joint_state_broadcaster` (parameters from `config/controllers.yaml`) and then loads controllers according to `controller_mode`:
   - `impedance`: loads `diana_duo_joint_impedance_example_controller`, passing its `robot_types` and the concatenated `k_gains` and `d_gains` of both arms through `--controller-ros-args`; the gains are taken from `joint_impedance_example_controller` in `<robot_type>_gazebo_controllers.yaml` of each arm.
   - `trajectory`: requires `gazebo_effort:=false` and loads the two trajectory controllers `left_<robot_type>_arm_controller` and `right_<robot_type>_arm_controller` from `config/duo_trajectory_controllers.yaml`.

The arm prefixes in the dual-arm description are fixed to `left` and `right`.

### MoveIt with Gazebo (Single Arm)

`moveit_gazebo.launch.py` is provided by `diana_moveit_config` and starts single-arm MoveIt together with the Gazebo simulation. Once RViz opens, select the planning group of your model (for example `diana7g2_arm`), set a goal, and click **Plan & Execute** to move the robot in Gazebo:

```bash
ros2 launch diana_moveit_config moveit_gazebo.launch.py robot_type:=diana7g2
```

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana3` | `diana3`, `diana7` or `diana7g2` |
| `use_rviz` | `true` | Whether to start RViz |
| `gz_args` | `-r empty.sdf` | Arguments forwarded to Gazebo |

It expands the robot description once from `urdf/diana.gazebo.urdf.xacro` of `diana_gazebo_bringup` (with `gazebo_effort` set to `false`) and passes the same description to `gazebo_diana_arm_example_controller.launch.py` (controller `<robot_type>_arm_controller`, without its RViz) and to `move_group.launch.py` (with `use_sim_time` set to `true`).

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-moveit-gazebo.webm" type="video/webm">
</video>
```

The recording above shows the result of the command above: `diana7g2` with MoveIt and Gazebo.

### MoveIt with Gazebo (Dual Arm)

`moveit_duo_gazebo.launch.py` is provided by `diana_moveit_config` and starts dual-arm MoveIt together with the Gazebo simulation:

```bash
ros2 launch diana_moveit_config moveit_duo_gazebo.launch.py
```

Its arguments are `robot_config_file` (default `diana_duo.config.yaml`), `use_rviz` (default `true`) and `gz_args` (default `-r`). The two arms in the configuration file may be any pair of supported models (`diana3`, `diana7`, `diana7g2`), `arm_prefixes` must be `['left', 'right']`, and `namespace` must be empty. It expands the description from `diana_duo.gazebo.urdf.xacro` (with `gazebo_effort` set to `false`), includes `gazebo_diana_duo_example_controller.launch.py` with `controller_mode:=trajectory`, and includes `move_group_duo.launch.py` (with `use_sim_time` set to `true` and the RViz configuration `moveit_diana_duo_gazebo.rviz`).

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-moveit-gazebo-duo.webm" type="video/webm">
</video>
```

The recording above shows the result of `ros2 launch diana_moveit_config moveit_duo_gazebo.launch.py`.

Once RViz opens, select the corresponding planning group, set a goal, and click **Plan & Execute** to move the robot in Gazebo.

## Controller Configuration

### Single-Arm Controller Files

`diana.gazebo.urdf.xacro` makes the `gz_ros2_control` plugin load `config/<robot_type>_gazebo_controllers.yaml`, and the spawner of the single-arm launch file uses the same file. The three files are declared under `/**`, share one structure, set the controller manager update rate to 1000 Hz, and declare these controllers (example controller types come from [diana_example_controllers](diana_example_controllers.md)):

| Controller name | Type |
| --- | --- |
| `<robot_type>_arm_controller` | `joint_trajectory_controller/JointTrajectoryController` |
| `joint_position_example_controller` | `diana_example_controllers/JointPositionExampleController` |
| `joint_velocity_example_controller` | `diana_example_controllers/JointVelocityExampleController` |
| `joint_impedance_example_controller` | `diana_example_controllers/JointImpedanceExampleController` |
| `joint_state_broadcaster` | `joint_state_broadcaster/JointStateBroadcaster` |
| `gravity_compensation_example_controller` | `diana_example_controllers/GravityCompensationExampleController` |
| `model_example_controller` | `diana_example_controllers/ModelExampleController` |
| `cartesian_impedance_example_controller` | `diana_example_controllers/CartesianImpedanceExampleController` |

The `robot_type` parameter of each example controller is set to the matching robot type; `joint_position_example_controller` and `joint_velocity_example_controller` have their parameter `gazebo` set to `true`; `model_example_controller`, `gravity_compensation_example_controller` and `cartesian_impedance_example_controller` have an empty `arm_prefix`. `<robot_type>_arm_controller` uses the `position` command interface and the `position` and `velocity` state interfaces, with joints `<robot_type>_joint1` to `<robot_type>_joint7`. The gains of `joint_impedance_example_controller` depend on the robot type:

| Robot type | `k_gains` | `d_gains` |
| --- | --- | --- |
| `diana3` | `24.0, 24.0, 24.0, 24.0, 10.0, 6.0, 2.0` | `2.0, 2.0, 2.0, 1.0, 1.0, 1.0, 0.5` |
| `diana7`, `diana7g2` | `48.0, 48.0, 48.0, 48.0, 20.0, 16.0, 12.0` | `4.0, 4.0, 4.0, 2.0, 2.0, 2.0, 1.5` |

### Dual-Arm Controller Files

The dual-arm descriptions make the `gz_ros2_control` plugin load `config/controllers.yaml`, and the `joint_state_broadcaster` spawner of the dual-arm launch file uses it as well. The file sets the `controller_manager` update rate to 1000 Hz and declares the types of `joint_state_broadcaster`, `diana_robot_state_broadcaster`, `diana_duo_joint_impedance_example_controller`, as well as `move_to_start_example_controller`, `joint_position_example_controller`, `joint_velocity_example_controller`, `joint_impedance_example_controller`, `gravity_compensation_example_controller`, `model_example_controller` and `cartesian_impedance_example_controller`. The parameters of `diana_duo_joint_impedance_example_controller` are `update_rate: 1000`, `robot_types: ['diana3', 'diana3']`, `arm_prefixes: ['left', 'right']` and a set of `k_gains` and `d_gains`; in `impedance` mode the launch file overrides `robot_types` and the gains according to the actual robot type.

`config/duo_trajectory_controllers.yaml` defines `left_<robot_type>_arm_controller` and `right_<robot_type>_arm_controller` for each of the three robot types, of type `joint_trajectory_controller/JointTrajectoryController`, with the `position` command interface, the `position` and `velocity` state interfaces, and joints `<left|right>_<robot_type>_joint1` to `_joint7`.

## `diana_gazebo_hardware`

`diana_gazebo_hardware` is a `gz_ros2_control` system plugin with the class name `diana_gazebo_hardware/DianaGazeboHardwareInterface` (base class `gz_ros2_control::GazeboSimSystemInterface`, library `diana_gz_hardware_plugins`, current version `3.5.3`). It loads the stock `gz_ros2_control/GazeboSimSystem` through pluginlib, wraps it, forwards all joint and sensor logic to it, and adds:

- **Gravity compensation**: a gravity model is built from the URDF with `pinocchio`, and `write()` adds the gravity torque to the torque (`effort`) commands, so torque-controlled joints stay gravity-compensated in simulation.
- **Model and state interfaces**: exports the `robot_model` and `robot_state` state interfaces under `<prefix><robot_type>`, so model-dependent controllers (such as `model_example_controller`) can be activated in simulation. The model is a libfranka for diana `franka::Model` built offline from an unprefixed URDF generated from `robots/<robot_type>/<robot_type>.urdf.xacro` of `diana_description`; `robot_state` is a `franka::RobotState` synthesized from the simulated joint positions and velocities.
- **TCP force/torque interfaces**: exports the six state interfaces `force.x`, `force.y`, `force.z`, `torque.x`, `torque.y`, `torque.z` under `<prefix><robot_type>_tcp`, with data from the external force estimated from the measured torque residual.
- **Cartesian pose interfaces**: exports 16 state interfaces `<prefix><i>/cartesian_pose_state` (the column-major 4x4 `O_T_EE`).

The command interfaces come unchanged from the wrapped system. The model, state, force/torque and pose interfaces are exported only when a single-arm `franka::Model` can be built for `robot_type`; the dual-arm descriptions use `robot_type` `diana_duo`, in which case the plugin provides only gravity compensation and passthrough.

`diana.gazebo.urdf.xacro` and the dual-arm descriptions use this plugin when `gazebo_effort` is `true` (the default of both example controller launch files) and `gz_ros2_control/GazeboSimSystem` otherwise.
