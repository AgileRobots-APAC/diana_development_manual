# MoveIt Configuration

Package name: `diana_moveit_config`

## Installation

See [Development Setup](../development.md).

## Package Overview

`diana_moveit_config` provides the MoveIt 2 configuration and launch files for Diana arms (`package.xml` description: "Contains Moveit2 configuration files for Diana robots", current version `3.5.3`). It contains:

- Six launch files:
  - `launch/moveit.launch.py`: the complete single-arm MoveIt stack, including `ros2_control` and RViz.
  - `launch/move_group.launch.py`: the single-arm `move_group` node (optionally with RViz), meant to be included by other launch files.
  - `launch/moveit_gazebo.launch.py`: single-arm MoveIt together with the Gazebo simulation.
  - `launch/moveit_duo.launch.py`: the complete dual-arm (Diana Duo) MoveIt stack.
  - `launch/move_group_duo.launch.py`: the dual-arm `move_group` node (optionally with RViz), meant to be included by other launch files.
  - `launch/moveit_duo_gazebo.launch.py`: dual-arm MoveIt together with the Gazebo simulation.
- Per-robot-type configuration directories `config/diana3`, `config/diana7` and `config/diana7g2`, each with six yaml files (`controllers.yaml`, `joint_limits.yaml`, `kinematics.yaml`, `ompl_planning.yaml`, `ros_controllers.yaml`, `ros_controllers_fake.yaml`).
- The RViz configurations `rviz/moveit_diana3.rviz`, `rviz/moveit_diana7.rviz`, `rviz/moveit_diana7g2.rviz`, `rviz/moveit_diana_duo.rviz` and `rviz/moveit_diana_duo_gazebo.rviz`.
- The scripts `scripts/wait_for_gazebo_planning_scene.py` and `scripts/wait_for_gazebo_duo_planning_scene.py`, which wait in a Gazebo scene until `joint_states` and the MoveIt planning scene agree before RViz is opened.

The robot description (URDF/xacro) and the semantic description (SRDF/xacro) are **not part of this package**: the single-arm launch files read `urdf/diana.urdf.xacro` from `diana_bringup` and `robots/<robot_type>/<robot_type>.srdf.xacro` from `diana_description`; the dual-arm ones read `urdf/diana_duo.urdf.xacro` from `diana_bringup` and `robots/<robot_type>_duo/<robot_type>_duo.srdf.xacro` from `diana_description`. `diana_description` is imported through the `dependency.repos` file in the source tree, see [Development Setup](../development.md).

```{note}
`moveit.launch.py` and `moveit_duo.launch.py` themselves start `ros2_control_node`, `robot_state_publisher`, `joint_state_publisher` and other nodes, so they are self-contained stacks. Do not additionally run a launch file of [diana_bringup](diana_bringup.md) for the same robot.
```

## Move Group

The single-arm planning group is called `<robot_type>_arm`, where `<robot_type>` is the value of the launch argument `robot_type`. Only the following three `robot_type` values have a `config/<robot_type>/` directory in this package:

| `robot_type` | Planning group | Config directory | Trajectory controller (`controllers.yaml`) | Joints |
| --- | --- | --- | --- | --- |
| `diana3` | `diana3_arm` | `config/diana3/` | `diana3_arm_controller` | `diana3_joint1` ... `diana3_joint7` |
| `diana7` | `diana7_arm` | `config/diana7/` | `diana7_arm_controller` | `diana7_joint1` ... `diana7_joint7` |
| `diana7g2` | `diana7g2_arm` | `config/diana7g2/` | `diana7g2_arm_controller` | `diana7g2_joint1` ... `diana7g2_joint7` |

The yaml files of the three directories have the same structure and differ only in the robot type prefix and the acceleration limits in `joint_limits.yaml`. The launch files read the yaml files under `config/<robot_type>/`; any other value has no configuration directory and cannot be launched. For the dual-arm setup the planning groups, controllers and joints carry the arm prefix, for example `left_diana7g2_arm`, `left_diana7g2_arm_controller` and `left_diana7g2_joint1`.

MoveIt hands trajectories to a `FollowJointTrajectory` action through `MoveItSimpleControllerManager` (action namespace `follow_joint_trajectory`, `default: true` in the single-arm configuration).

## Usage

### Launch Arguments

`moveit.launch.py` declares the following arguments (pass them as `name:=value`). `robot_type` and `robot_ip` have defaults in the launch file, but please pass them explicitly in every command:

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana3` (pass explicitly) | Robot type: `diana3`, `diana7` or `diana7g2`, matching your robot |
| `robot_ip` | `192.168.10.75` (pass explicitly) | Hostname or IP address of the robot (the default address of the A network port of the Diana controller is `192.168.10.75`). Not connected when fake hardware is used |
| `namespace` | empty | Namespace of `move_group`, RViz, `robot_state_publisher`, `ros2_control_node`, `joint_state_publisher` and the controller spawners |
| `load_gripper` | `false` | A leftover inherited from franka_ros2 that can only be `false` (`true` is not supported); passed to the URDF and SRDF as the xacro argument `hand`; see [Gripper Is Not Supported](../../overview.md) |
| `ee_id` | `diana_hand` | End-effector ID: `none`, `diana_hand` or `cobot_pump` |
| `use_fake_hardware` | `false` | Use fake hardware without connecting to a robot |
| `fake_sensor_commands` | `false` | Fake sensor command switch passed to xacro; only effective when `use_fake_hardware` is `true` |
| `db` | `False` | Database flag, not used by the launch file |
| `use_rviz` | `true` | Whether to start RViz (uses `rviz/moveit_<robot_type>.rviz`) |

`moveit.launch.py` starts these nodes: `move_group` (`moveit_ros_move_group`), `rviz2` (when `use_rviz` is `true`), `robot_state_publisher`, `ros2_control_node` (with `joint_states` remapped to `diana/joint_states`; the whole launch shuts down when this process exits) and `joint_state_publisher` (aggregating `diana/joint_states` at 30 Hz), and loads `<robot_type>_arm_controller` and `joint_state_broadcaster` with the `controller_manager spawner`; when `use_fake_hardware` is `false` it also loads `diana_robot_state_broadcaster`. The parameter file of `ros2_control_node` is `ros_controllers_fake.yaml` with fake hardware and `ros_controllers.yaml` otherwise. At startup the `Move Group Namespace` in the RViz configuration is set to match `namespace`, and the result is written to a temporary copy that is passed to RViz.

### Fake Hardware

Verify the MoveIt configuration without a robot. Fake hardware does not connect to `robot_ip`:

```bash
ros2 launch diana_moveit_config moveit.launch.py robot_type:=diana7g2 robot_ip:=192.168.10.75 use_fake_hardware:=true
```

After startup, enable the `MotionPlanning` display in RViz, choose `<robot_type>_arm` as `Planning Group`, set a goal pose and click Plan / Execute. With fake hardware the trajectory controller uses the `position` command interface, and `mock_components/GenericSystem` mirrors the command into the state, so the model follows the trajectory. Without a graphical environment add `use_rviz:=false`; the `move_group` node provides the standard MoveIt `MoveGroup` action.

### Real Robot

```bash
ros2 launch diana_moveit_config moveit.launch.py robot_type:=diana7g2 robot_ip:=<robot-ip> use_fake_hardware:=false
```

```{warning}
The real-robot command makes the arm execute trajectories planned by MoveIt. Before executing, make sure the workspace is free of people and obstacles, the emergency stop is within reach, the robot meets the control-mode and network prerequisites, and check the planned path in RViz at a low velocity scaling first. See [Safety Boundaries](../../../reference/safety.md), [Network Configuration](../../../programming/network.md) and the [FCI Overview](../../../fci/overview.md) for details.
```

### Gazebo Simulation

`moveit_gazebo.launch.py` starts single-arm MoveIt together with the Gazebo simulation:

```bash
ros2 launch diana_moveit_config moveit_gazebo.launch.py robot_type:=diana7g2
```

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana3` | `diana3`, `diana7` or `diana7g2` |
| `use_rviz` | `true` | Whether to start RViz |
| `gz_args` | `-r empty.sdf` | Arguments forwarded to Gazebo |

It expands the robot description once from `urdf/diana.gazebo.urdf.xacro` of `diana_gazebo_bringup` (with `gazebo_effort` set to `false`) and passes the same description to `gazebo_diana_arm_example_controller.launch.py` (controller `<robot_type>_arm_controller`, without its RViz) and to `move_group.launch.py` (with `use_sim_time` set to `true`). See [diana_gazebo_bringup](diana_gazebo_bringup.md) for the Gazebo side.

### Dual Arm

`moveit_duo.launch.py` reads the dual-arm configuration file of `diana_bringup` (entry `DIANA_DUO`, see [diana_bringup](diana_bringup.md)) and starts the complete Diana Duo MoveIt stack:

```bash
ros2 launch diana_moveit_config moveit_duo.launch.py
```

| Argument | Default | Description |
| --- | --- | --- |
| `robot_config_file` | `diana_duo.config.yaml` | A bare file name is looked up in the `config` directory of `diana_bringup`; a path also works |
| `use_rviz` | empty | When non-empty, overrides `use_rviz` from the configuration file |

Robot types, prefixes and IPs come from the configuration file; passing `robot_type`, `robot_ip`, `robot_ips` or `rviz` raises an error. `robot_types` must be two identical supported models and `arm_prefixes` two distinct non-empty prefixes; with real hardware `robot_ips` must be two distinct addresses and `thread_priority` must be 98 or 99 (the controller manager uses priority 97). The file starts `robot_state_publisher`, `ros2_control_node` and `joint_state_publisher`, loads `joint_state_broadcaster` and one `<prefix>_<robot_type>_arm_controller` per arm (with the `position` command interface on fake hardware, or the `effort` command interface with the gains from `ros_controllers.yaml` on real hardware), and includes `move_group_duo.launch.py` (RViz configuration `moveit_diana_duo.rviz`).

`moveit_duo_gazebo.launch.py` starts dual-arm MoveIt together with the Gazebo simulation:

```bash
ros2 launch diana_moveit_config moveit_duo_gazebo.launch.py
```

Its arguments are `robot_config_file` (default `diana_duo.config.yaml`), `use_rviz` (default `true`) and `gz_args` (default `-r`). Both arms in the configuration file must have the same supported model, `arm_prefixes` must be `['left', 'right']`, and `namespace` must be empty. It expands the description from `diana_duo.gazebo.urdf.xacro` (with `gazebo_effort` set to `false`), includes `gazebo_diana_duo_example_controller.launch.py` with `controller_mode:=trajectory`, and includes `move_group_duo.launch.py` (with `use_sim_time` set to `true` and the RViz configuration `moveit_diana_duo_gazebo.rviz`).

The dual-arm `move_group_duo.launch.py` expands the single-arm `kinematics.yaml`, `joint_limits.yaml` and `ompl_planning.yaml` per arm prefix and sets `moveit_manage_controllers` to `False`.

## Configuration Files

Each of the three robot type directories (written as `config/<robot_type>/`) contains these files:

::::{list-table}
:header-rows: 1
:widths: 24 76

* - File
  - Content
* - `kinematics.yaml`
  - Kinematics solver of `<robot_type>_arm`:
    - solver: `kdl_kinematics_plugin/KDLKinematicsPlugin`
    - `kinematics_solver_search_resolution: 0.005`
    - `kinematics_solver_timeout: 0.005`
* - `joint_limits.yaml`
  - Default planning scaling factors and the acceleration limits of joints 1 to 7:
    - `default_velocity_scaling_factor: 0.1`, `default_acceleration_scaling_factor: 0.1`
    - `has_acceleration_limits: true`; `max_acceleration` is 50% of the SDK joint acceleration limit, see the table below; position and velocity limits are inherited from `diana_description`
* - `ompl_planning.yaml`
  - The OMPL `planner_configs` and the lists of planners available to `<robot_type>_arm` and `<robot_type>_arm_hand`
* - `controllers.yaml`
  - MoveIt `MoveItSimpleControllerManager` configuration:
    - controller: `<robot_type>_arm_controller`
    - action namespace: `follow_joint_trajectory`
    - type: `FollowJointTrajectory`
    - joints 1 to 7
* - `ros_controllers.yaml`
  - ros2_control configuration for real hardware:
    - update rate 1000 Hz, `thread_priority` 97, `manage` and `print_warnings` under `overruns` both `false`
    - `<robot_type>_arm_controller`: `joint_trajectory_controller/JointTrajectoryController`, command interface `effort`, state interfaces `position` and `velocity`
    - `joint_state_broadcaster`
    - `diana_robot_state_broadcaster` (parameter `robot_type` set to the robot type, empty `arm_prefix`)
* - `ros_controllers_fake.yaml`
  - ros2_control configuration for fake hardware:
    - update rate 1000 Hz
    - `<robot_type>_arm_controller`: `joint_trajectory_controller/JointTrajectoryController`, command interface `position`, state interfaces `position` and `velocity`
    - `joint_state_broadcaster`
    - `diana_robot_state_broadcaster`
::::

`max_acceleration` (rad/s²) of joints 1 to 7 in `joint_limits.yaml`:

| Robot type | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `diana3` | 3.93 | 3.93 | 3.93 | 3.93 | 4.71 | 4.71 | 5.76 |
| `diana7` | 4.71 | 4.71 | 5.50 | 5.50 | 7.07 | 7.07 | 7.07 |
| `diana7g2` | 4.71 | 4.71 | 5.50 | 5.50 | 6.28 | 7.07 | 7.07 |

Gains of the trajectory controller in `ros_controllers.yaml` (`i` is 0 and `i_clamp` is 1 for all joints), identical for the three robot types:

| Joint | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `p` | 600 | 600 | 600 | 600 | 250 | 150 | 50 |
| `d` | 30 | 30 | 30 | 30 | 10 | 10 | 5 |

The single-arm launch files additionally set in code: the planning plugin `ompl_interface/OMPLPlanner`, `start_state_max_bounds_error: 0.1`, the request adapters (`ResolveConstraintFrames`, `ValidateWorkspaceBounds`, `CheckStartStateBounds`, `CheckStartStateCollision`), the response adapters (`AddTimeOptimalParameterization`, `ValidateSolution`, `DisplayMotionPath`), the trajectory execution parameters (`moveit_manage_controllers: True`, `allowed_execution_duration_scaling: 1.2`, `allowed_goal_duration_margin: 0.5`, `allowed_start_tolerance: 0.01`) and the four `publish_*` switches of the planning scene monitor (all `True`).

## `move_group.launch.py`

`move_group.launch.py` starts the `move_group` node and reads the same yaml files under `config/<robot_type>/` as `moveit.launch.py`. It does not start `ros2_control_node` or controllers and cannot form a complete stack on its own; `diana.joint_impedance_with_ik_example_controller.launch.py` in [diana_bringup](diana_bringup.md) and `moveit_gazebo.launch.py` of this package include it. The robot description is generated from `urdf/diana.urdf.xacro` of `diana_bringup`, or given directly through `diana_gazebo_description_xml` or `robot_description_file`. It declares these arguments:

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana3` | Robot type: `diana3`, `diana7` or `diana7g2` |
| `robot_ip` | `192.168.10.75` | Hostname or IP address of the robot |
| `namespace` | empty | Namespace of `move_group` and RViz |
| `load_gripper` | `false` | A leftover inherited from franka_ros2 that can only be `false` (`true` is not supported); passed to the URDF and SRDF as the xacro argument `hand`; see [Gripper Is Not Supported](../../overview.md) |
| `ee_id` | `diana_hand` | End-effector ID: `none`, `diana_hand` or `cobot_pump` |
| `use_fake_hardware` | `false` | Fake hardware switch passed to xacro |
| `fake_sensor_commands` | `false` | Fake sensor command switch passed to xacro |
| `arm_prefix` | empty | Arm prefix (used to tell several arms apart); when non-empty, the robot type name in the yaml files is replaced by `<arm_prefix>_<robot_type>` |
| `db` | `False` | Database flag, not used by the launch file |
| `use_sim_time` | `false` | Whether `move_group` and RViz use simulation time |
| `use_rviz` | `false` | Whether to start RViz (`rviz/moveit_<robot_type>.rviz`) |
| `robot_description_file` | empty | Optional URDF file path; when non-empty it replaces the xacro-generated description |

In Gazebo (when `diana_gazebo_description_xml` is passed) and with `use_rviz` set to `true`, it first runs `wait_for_gazebo_planning_scene.py` and starts RViz only after `joint_states` and the MoveIt planning scene agree; if the wait fails, RViz is skipped.

To change the inverse kinematics solver, edit `kinematics_solver` in `config/<robot_type>/kinematics.yaml`.
