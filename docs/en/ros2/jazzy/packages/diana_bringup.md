# Bringup and Runtime Configuration

Package name: `diana_bringup`

## Installation

See [Development Setup](../development.md).

## Package Overview

`diana_bringup` provides the launch files and run-time configurations for using Diana arms with `ros2_control` (`package.xml` description: "Package with launch files and run-time configurations for using Diana robots with ros2_control", current version `3.5.3`). It combines `diana_description` (the robot model), `diana_hardware` (the `ros2_control` hardware interface), `diana_robot_state_broadcaster`, `diana_example_controllers`, and, for the dual-arm setup, `diana_selfcollision`, and supports namespaced launches. `package.xml` also declares runtime dependencies such as `joy`, `teleop_twist_joy`, and `teleop_twist_keyboard`.

The package installs the `config`, `launch`, `urdf`, and `rviz` directories and provides the Python module `diana_bringup.launch_utils` (YAML loading, parsing of comma-separated parameters and string lists, validation of dual-arm configurations).

| File | Purpose |
| --- | --- |
| `launch/diana.launch.py` | Starts the core nodes for a single arm (see the section "Single-Arm Launch File") |
| `launch/diana.example_controllers.launch.py` | Reads a robot configuration file, includes `diana.launch.py` for each robot in it, and loads example controllers |
| `launch/diana.joint_impedance_with_ik_example_controller.launch.py` | Loads `joint_impedance_with_ik_example_controller` and starts `move_group.launch.py` of `diana_moveit_config` for each robot |
| `launch/diana_duo.launch.py` | Dual-arm (Diana Duo) launch file |
| `config/controllers.yaml` | `ros2_control` controller types and parameters |
| `config/diana.config.yaml` | Example single-arm robot configuration file |
| `config/diana_duo.config.yaml` | Example dual-arm robot configuration file |
| `config/xbox.config.yaml` | Xbox gamepad parameter file for `teleop_twist_joy` |
| `urdf/diana.urdf.xacro`, `urdf/diana_duo.urdf.xacro` | xacro entry points that add the `ros2_control` hardware description on top of the `diana_description` model |
| `rviz/diana.visualize.rviz`, `rviz/diana_duo.visualize.rviz` | RViz display configurations |

`urdf/diana.urdf.xacro` includes `robots/<robot_type>/<robot_type>.urdf.xacro` of `diana_description`, generates the `ros2_control` description with `diana_arm.ros2_control.xacro` and `diana_arm_hardware_plugins.xacro` of `diana_hardware`, and selects the hardware plugin from `use_fake_hardware`: when it is `true`, `mock_components/GenericSystem` is used (`fake_sensor_commands` is passed to its `mock_sensor_commands` parameter); otherwise `diana_hardware/DianaHardwareInterface` is used with `robot_ip` and `arm_prefix`.

```{warning}
With `use_fake_hardware` set to `false`, the commands on this page connect to a real arm and may make it move. Before running them, make sure the workspace is clear of people and obstacles, the emergency stop is within reach, and the robot is in a state that allows external control, and read [Safety Boundaries](../../../reference/safety.md) first. For FCI and network prerequisites see the [FCI Overview](../../../fci/overview.md) and [Network Configuration](../../../programming/network.md).
```

## Single-Arm Launch File

`diana.launch.py` starts `robot_state_publisher`, `ros2_control_node`, `joint_state_publisher`, and the basic broadcasters for one arm, and optionally RViz. It generates `robot_description` from `urdf/diana.urdf.xacro` and uses the file given by `controllers_yaml` as the parameter file of `ros2_control_node`.

### Launch Arguments

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana3` (pass it explicitly) | Arm model: `diana3`, `diana7`, or `diana7g2`; must match your arm |
| `arm_prefix` | Empty string | Arm name prefix; when non-empty, xacro appends `_` to it and uses it in joint, link, and interface names |
| `namespace` | Empty string | Namespace of all nodes |
| `robot_ip` | `192.168.10.75` | Hostname or IP address of the robot; the default address of the A network port of the Diana controller is `192.168.10.75` |
| `load_gripper` | `false` | A leftover inherited from franka_ros2 that can only be `false` (the default; `true` is not supported); passed as the xacro argument `hand`; see [Gripper Is Not Supported](../../overview.md) |
| `use_fake_hardware` | `false` | Whether to use simulated hardware |
| `fake_sensor_commands` | `false` | Sensor command option of the simulated hardware |
| `use_rviz` | `false` | Whether to start RViz (`rviz/diana.visualize.rviz`) |
| `joint_state_rate` | `30` | Publish rate of `joint_state_publisher` (Hz) |
| `load_diana_robot_state_broadcaster` | `true` | Whether to load `diana_robot_state_broadcaster` with real hardware |
| `controllers_yaml` | `config/controllers.yaml` of `diana_bringup` | Controller parameter file; may be replaced with your own |

With real hardware, `diana_hardware` checks after connecting whether `robot_type` in the URDF matches the actual robot; if not, initialization of the hardware interface fails. The arm type is selected at runtime from `robot_type`, so one build of libfranka for diana serves all models and no rebuild is needed to switch; see [Development Setup](../development.md).

With real hardware:

```bash
ros2 launch diana_bringup diana.launch.py robot_type:=diana7g2 robot_ip:=192.168.10.75
```

Without a robot, using simulated hardware:

```bash
ros2 launch diana_bringup diana.launch.py robot_type:=diana7g2 use_fake_hardware:=true use_rviz:=true
```

### Started Nodes

`diana.launch.py` starts the following under the given `namespace`:

| Entry | Description |
| --- | --- |
| `robot_state_publisher` | Publishes `robot_description` and TF |
| `ros2_control_node` (`controller_manager`) | Loads the hardware interface and runs the controllers; besides `controllers_yaml` it receives the parameters `robot_type`, `load_gripper` (not supported), and `arm_prefix`; the whole launch shuts down when this process exits |
| `joint_state_publisher` | Publishes the aggregated `joint_states` at `joint_state_rate`, with `diana/joint_states` as its source |
| `spawner joint_state_broadcaster` | Loads and activates `joint_state_broadcaster` with `--param-file <controllers_yaml>`, with its `joint_states` remapped to `diana/joint_states` |
| `spawner diana_robot_state_broadcaster` | Loads and activates `diana_robot_state_broadcaster` with `--param-file <controllers_yaml>`; started only when `load_diana_robot_state_broadcaster` is `true` and `use_fake_hardware` is not `true` |
| `rviz2` | Started only when `use_rviz` is `true`, with the configuration `rviz/diana.visualize.rviz` |

A `spawner` only loads and activates a controller and then exits, so `ros2 node list` shows the loaded controller nodes rather than the `spawner`. `diana.launch.py` does not load example controllers; they are loaded by the launch file described in the next section. Controller names and types are listed in the section "Controller Configuration File"; see [diana_robot_state_broadcaster](diana_robot_state_broadcaster.md) for the broadcaster.

With real hardware, `diana_hardware` also creates the nodes `service_server` and `action_server` inside the `ros2_control_node` process; see the section "Non-realtime Robot Parameter Setting".

List the loaded controllers and their states with:

```bash
ros2 control list_controllers
```

```{important}
`diana_hardware` works in only one control mode at a time. Before switching to a controller of a different mode, deactivate the current one. See [diana_hardware](diana_hardware.md) for the interfaces.
```

```{figure} ../../../../_static/images/ros2-jazzy-bringup-launch-en.png
:alt: Launch structure of the example controller launch file
:width: 100%

`diana.example_controllers.launch.py` reads the robot configuration file, includes `diana.launch.py` once per robot, and then loads the requested controllers; items with a dashed outline start only when the matching condition holds.
```

### Namespaces

The `namespace` argument applies to `robot_state_publisher`, `ros2_control_node`, `joint_state_publisher`, and every `spawner`, so topics, services, and the controller manager all live in that namespace. The default empty string means no namespace.

| Object | Without namespace | With namespace (`NS_1` as an example) |
| --- | --- | --- |
| Controller manager | `/controller_manager` | `/NS_1/controller_manager` |
| Aggregated joint state topic | `/joint_states` | `/NS_1/joint_states` |

When launched in a namespace, `ros2 control` commands need `-c` to select the matching controller manager, for example:

```bash
ros2 control list_controllers -c /NS_1/controller_manager
```

## Example Controller Launch File

`diana.example_controllers.launch.py` reads a YAML robot configuration file, includes `diana.launch.py` once for each robot in it, and uses a `spawner` to load, for each robot, one controller taken from `controller_names`. Command-line arguments cannot tell different robots apart, so use this file for multi-robot and namespace setups. For the dual-arm setup use `diana_duo.launch.py`.

### Example Controller Launch Arguments

| Argument | Default | Description |
| --- | --- | --- |
| `robot_config_file` | `diana.config.yaml` | Robot configuration file. A bare file name is looked up in the `config` directory of `diana_bringup`; a full path also works |
| `controllers_yaml` | `config/controllers.yaml` of `diana_bringup` | Controller parameter file, passed both to `diana.launch.py` and to the controller `spawner` |
| `controller_names` | None (must be given on the command line) | Comma-separated controller names; must be names declared in `controllers_yaml` |
| `robot_ips` | Empty string | Comma-separated IP list; when non-empty it overrides `robot_ip` in the configuration file |

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
  robot_ips:=192.168.10.75 \
  controller_names:=gravity_compensation_example_controller
```

`robot_type` is not a command-line argument; it is taken from the `robot_type` field of each robot in the configuration file, so first change it to the model of your arm. Every controller is loaded by a `spawner` with `--controller-manager-timeout 30` and `--param-file <controllers_yaml>`. See [diana_example_controllers](diana_example_controllers.md) for the purpose and prerequisites of each controller.

```{warning}
Example controllers move the arm or output torques. With real hardware, first confirm that the workspace is clear and the emergency stop is within reach, and bring the arm into a pose suitable for the example. With `use_fake_hardware` set to `"true"` in the configuration file, no real robot is connected.
```

### Robot Configuration File

The top-level keys of the configuration file are arbitrary identifiers for the robots (such as `ROBOT1`); each entry describes one robot. The entry in `diana.config.yaml` is as follows; all fields except `use_rviz` are passed on to `diana.launch.py`:

| Field | Default | Description |
| --- | --- | --- |
| `robot_type` | `"diana7g2"` | Arm model: `diana3`, `diana7`, or `diana7g2` |
| `arm_prefix` | `""` | Optional prefix for joint and link names |
| `fake_sensor_commands` | `"false"` | Simulated sensor commands |
| `joint_state_rate` | `30` | Joint state publish rate (Hz) |
| `load_gripper` | `"false"` | Can only be `"false"` (`"true"` is not supported). Passed to `diana.launch.py`; see [Gripper Is Not Supported](../../overview.md) |
| `namespace` | `""` | Namespace of this robot; must be unique across robots in a multi-robot setup |
| `robot_ip` | `"192.168.10.75"` | Robot IP or hostname |
| `use_fake_hardware` | `"false"` | Whether to use simulated hardware; change to `"true"` to run without a robot |
| `use_rviz` | `"true"` | Start RViz when `"true"` |

An entry may additionally contain `load_diana_robot_state_broadcaster`; when it is absent, `"true"` is passed to `diana.launch.py`. Quote boolean values as `"true"` or `"false"`.

When any entry has `use_rviz` set to `"true"`, the launch file starts a single `rviz2` instance (configuration `rviz/diana.visualize.rviz` of `diana_bringup`) shared by all robots. For a custom configuration file, copy `diana.config.yaml` as a template and keep all of its fields. For several robots, add entries to the file (the file already contains two commented-out examples, `ROBOT2` and `ROBOT3`, with the namespaces `NS_2` and `NS_3`) and give each robot a different `namespace` and its own `robot_ip`. Using a custom configuration file:

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
  robot_config_file:=/path/to/my_robots.config.yaml \
  controller_names:=gravity_compensation_example_controller
```

### Controller Names and Robot IP Lists

`controller_names` and `robot_ips` are comma-separated lists that map one-to-one onto the robots in the configuration file, in order:

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
  robot_ips:=<robot-ip-1>,<robot-ip-2> \
  controller_names:=gravity_compensation_example_controller,joint_impedance_example_controller
```

The rules (see `diana_bringup.launch_utils.get_parameter_for_config`) are:

- When the list length equals the number of robots, the N-th value is used for the N-th robot;
- When the lengths differ, the first value is used for all robots (with a warning when there is more than one robot);
- When `robot_ips` is empty, `robot_ip` from the configuration file is used;
- An empty `controller_names` prints an error and exits the launch.

### Joint Impedance Example with Inverse Kinematics

`diana.joint_impedance_with_ik_example_controller.launch.py` has a single argument, `robot_config_file` (default `diana.config.yaml`, looked up as above). It includes `diana.example_controllers.launch.py` with `controller_names` fixed to `joint_impedance_with_ik_example_controller`, and for each robot in the configuration file it includes `move_group.launch.py` of `diana_moveit_config`, passing the entry's `robot_type`, `robot_ip`, `namespace`, `load_gripper`, `use_fake_hardware`, `fake_sensor_commands`, `use_rviz`, and `arm_prefix`. The controller solves inverse kinematics through the `compute_ik` service provided by `move_group`; see [diana_moveit_config](diana_moveit_config.md) for `move_group.launch.py`.

```bash
ros2 launch diana_bringup diana.joint_impedance_with_ik_example_controller.launch.py \
  robot_config_file:=diana.config.yaml
```

## Dual-Arm Launch File

`diana_duo.launch.py` is for the Diana Duo dual-arm setup. From `urdf/diana_duo.urdf.xacro` it generates one `ros2_control` hardware component per arm, starts the core dual-arm nodes under the `namespace` given in the configuration file, and optionally loads one controller. The dual-arm setup does not automatically start a `diana_robot_state_broadcaster` per arm.

### Dual-Arm Launch Arguments

| Argument | Default | Description |
| --- | --- | --- |
| `robot_config_file` | `config/diana_duo.config.yaml` of `diana_bringup` | Dual-arm configuration file; a bare file name is looked up in the `config` directory |
| `controllers_yaml` | `config/controllers.yaml` of `diana_bringup` | Controller parameter file |
| `controller_name` | Empty string | Optional motion controller; only one can be loaded. When empty, only the robots and state broadcasting are started. The dual-arm example uses `diana_duo_joint_impedance_example_controller`, which is declared in `controllers.yaml` |
| `use_rviz` | Empty string | When non-empty, overrides `use_rviz` from the configuration file; `true` or `false` |

Bring up both arms without a motion controller:

```bash
ros2 launch diana_bringup diana_duo.launch.py
```

RViz opens with the model of the two arms. The models come from `robot_types` in the configuration file, so changing `robot_types` changes what is displayed:

```{figure} ../../../../_static/images/ros2-jazzy-diana-duo-diana3.png
:alt: diana3_duo displayed in RViz
:width: 100%

`robot_types` set to `['diana3','diana3']`: the `diana3_duo` model in RViz.
```

```{figure} ../../../../_static/images/ros2-jazzy-diana-duo-diana7g2.png
:alt: diana7g2_duo displayed in RViz
:width: 100%

`robot_types` set to `['diana7g2','diana7g2']`: the `diana7g2_duo` model in RViz.
```

Run the dual-arm joint impedance example:

```bash
ros2 launch diana_bringup diana_duo.launch.py \
  controller_name:=diana_duo_joint_impedance_example_controller
```

Robot types, IPs, and prefixes come from the configuration file, not from command-line arguments.

```{warning}
`diana_duo_joint_impedance_example_controller` makes both arms output torques and move. With real hardware, first confirm that the space around both arms is clear and the emergency stops are within reach. In the default `diana_duo.config.yaml`, `use_fake_hardware` is `"false"`, which connects to real robots.
```

### Dual-Arm Configuration File

`diana_duo.config.yaml` has a single entry, `DIANA_DUO`. It must contain the three string lists `robot_types`, `robot_ips`, and `arm_prefixes`; otherwise the launch suggests `diana.example_controllers.launch.py` instead and exits. The launch also checks that each of the three lists has exactly two entries, that the prefixes in `arm_prefixes` are unique, that the models are among `diana3`, `diana7`, and `diana7g2`, and that the models are exactly two (the two arms may have different models, for example `diana3` on the left and `diana7` on the right). `urdf/diana_duo.urdf.xacro` reads the matching element of these lists for arm 0 and arm 1 in order, and appends `_` to each prefix.

| Field | Default | Description |
| --- | --- | --- |
| `robot_types` | `"['diana3','diana3']"` | Models of the two arms; the two entries may be the same or different |
| `arm_prefixes` | `"['left','right']"` | Prefixes of the two arms |
| `robot_ips` | `"['192.168.10.75','192.168.10.76']"` | IP of each robot; fill in the actual addresses |
| `load_gripper` | `"false"` | Can only be `"false"` (`"true"` is not supported). Passed to the URDF and SRDF as the xacro argument `hand`; see [Gripper Is Not Supported](../../overview.md) |
| `use_fake_hardware` | `"false"` | Whether to use simulated hardware; change to `"true"` to run without robots |
| `fake_sensor_commands` | `"false"` | Simulated sensor commands |
| `joint_state_rate` | `1000` | Joint state publish rate (Hz) |
| `namespace` | `""` | Namespace |
| `use_rviz` | `"true"` | Start RViz when `"true"` |
| `thread_priority` | `98` | Thread priority of the hardware interface |

### Dual-Arm Started Nodes

`diana_duo.launch.py` generates the two hardware components as asynchronous components (`is_async` is `true`) and starts:

| Entry | Description |
| --- | --- |
| `robot_state_publisher` | Publishes the dual-arm `robot_description` and TF |
| `ros2_control_node` (`controller_manager`) | Receives `controllers_yaml` plus `robot_types` and `arm_prefixes`, with `joint_states` remapped to `diana/joint_states`; the whole launch shuts down when this process exits |
| `joint_state_publisher` | Aggregates `diana/joint_states` at `joint_state_rate` |
| `spawner joint_state_broadcaster` | Loads and activates `joint_state_broadcaster` with `--param-file <controllers_yaml>` |
| `spawner <controller_name>` | Started only when `controller_name` is non-empty, with `--controller-manager-timeout 30` and `--param-file <controllers_yaml>` |
| `rviz2` | Started only when `use_rviz` is `true`, with the configuration `rviz/diana_duo.visualize.rviz` |
| `self_collision_node` | Self-collision monitor from [diana_selfcollision](diana_selfcollision.md); its `robot_description_semantic` parameter is generated from `robots/<robot_type>_duo/<robot_type>_duo.srdf.xacro` of `diana_description` |

## Controller Configuration File

`config/controllers.yaml` declares the `controller_manager` parameters and the type and parameters of each controller under the wildcard namespace `/**`, so it can be used in any namespace. `diana.launch.py` and `diana_duo.launch.py` use it as the parameter file of `ros2_control_node`, and the `spawner` of the example controllers uses it as well.

General `controller_manager` parameters: `update_rate` is `1000`, `thread_priority` is `97`, and `manage` and `print_warnings` under `overruns` are both `false`.

Controllers with a declared type:

| Controller name | Type |
| --- | --- |
| `joint_state_broadcaster` | `joint_state_broadcaster/JointStateBroadcaster` |
| `diana_robot_state_broadcaster` | `diana_robot_state_broadcaster/DianaRobotStateBroadcaster` |
| `gravity_compensation_example_controller` | `diana_example_controllers/GravityCompensationExampleController` |
| `joint_impedance_example_controller` | `diana_example_controllers/JointImpedanceExampleController` |
| `joint_impedance_with_ik_example_controller` | `diana_example_controllers/JointImpedanceWithIKExampleController` |
| `cartesian_impedance_example_controller` | `diana_example_controllers/CartesianImpedanceExampleController` |
| `cartesian_pose_example_controller` | `diana_example_controllers/CartesianPoseExampleController` |
| `cartesian_velocity_example_controller` | `diana_example_controllers/CartesianVelocityExampleController` |
| `cartesian_orientation_example_controller` | `diana_example_controllers/CartesianOrientationExampleController` |
| `elbow_example_controller` | `diana_example_controllers/ElbowExampleController` |
| `cartesian_pose_elbow_example_controller` | `diana_example_controllers/CartesianElbowExampleController` |
| `joint_position_example_controller` | `diana_example_controllers/JointPositionExampleController` |
| `joint_velocity_example_controller` | `diana_example_controllers/JointVelocityExampleController` |
| `model_example_controller` | `diana_example_controllers/ModelExampleController` |
| `move_to_start_example_controller` | `diana_example_controllers/MoveToStartExampleController` |
| `diana_duo_joint_impedance_example_controller` | `diana_example_controllers/DianaDuoJointImpedanceExampleController` |

Controllers that have parameters in the file:

| Controller | Parameters |
| --- | --- |
| `joint_impedance_example_controller` | `k_gains` (`50.0, 50.0, 50.0, 50.0, 20.0, 10.0, 5.0`), `d_gains` (`4.0, 4.0, 4.0, 2.0, 2.0, 2.0, 1.0`) |
| `joint_impedance_with_ik_example_controller` | `k_gains` (`600.0, 600.0, 600.0, 600.0, 250.0, 150.0, 50.0`), `d_gains` (`30.0, 30.0, 30.0, 30.0, 10.0, 10.0, 5.0`) |
| `move_to_start_example_controller` | `k_gains` (`600.0, 600.0, 600.0, 600.0, 250.0, 150.0, 50.0`), `d_gains` (`30.0, 30.0, 30.0, 20.0, 10.0, 10.0, 5.0`) |
| `gravity_compensation_example_controller` | `robot_type` and `arm_prefix` are both empty strings, meaning they are resolved from the actual single-arm `ros2_control` description |
| `diana_robot_state_broadcaster` | `convenience_publish_rate` (`1000`, publish rate of the convenience topics, clamped to the update rate of this controller); `state_interfaces` is `robot_state` |
| `diana_duo_joint_impedance_example_controller` | `update_rate` (`1000`), `k_gains` (`24.0, 24.0, 24.0, 24.0, 10.0, 6.0, 2.0`), `d_gains` (`2.0, 2.0, 2.0, 1.0, 1.0, 1.0, 0.5`) |

Only controllers loaded by a `spawner` appear in the controller manager. To use a different controller, stop the current launch and start it again with another `controller_names`. See [diana_example_controllers](diana_example_controllers.md) for the purpose and prerequisites of each controller.

## Gamepad Teleoperation Parameter File

`config/xbox.config.yaml` is a parameter file for the `teleop_twist_joy` node (node name `teleop_twist_joy_node`), also declared under `/**`, for an Xbox gamepad. No launch file of this package loads it; when needed, start it yourself together with `joy_node` of `joy` and `teleop_twist_joy`.

| Parameter | Value | Description |
| --- | --- | --- |
| `axis_linear.x`, `axis_linear.y` | `1`, `0` | Left stick |
| `axis_angular.yaw` | `3` | Right stick, sideways |
| `scale_linear.x`, `scale_linear.y` | `0.0525` | Normal speed |
| `scale_angular.yaw` | `0.075` | Normal speed |
| `scale_linear_turbo.x`, `scale_linear_turbo.y` | `0.35` | Turbo mode |
| `scale_angular_turbo.yaw` | `0.5` | Turbo mode |
| `enable_button` | `5` | Hold RB to output velocities |
| `enable_turbo_button` | `4` | Hold LB for turbo mode |
| `publish_stamped_twist` | `true` | Publish stamped twist messages |

## Non-realtime Robot Parameter Setting

With the real hardware interface (`use_fake_hardware` set to `false`), `diana_hardware` creates a node named `service_server` for each hardware component inside the `ros2_control_node` process. It offers the following non-realtime parameter services. The namespace of the node is the hardware parameter `prefix` without its trailing `_`: empty for a single arm without `arm_prefix`, and a prefix such as `left` or `right` for the dual-arm setup. The table lists names relative to the node; when launched in a namespace, rely on the actual output of `ros2 service list`.

### Service List

| Service | Type | Request fields |
| --- | --- | --- |
| `service_server/set_joint_stiffness` | `diana_msgs/srv/SetJointStiffness` | `joint_stiffness` (7 values) |
| `service_server/set_cartesian_stiffness` | `diana_msgs/srv/SetCartesianStiffness` | `cartesian_stiffness` (x, y, z, roll, pitch, yaw; 6 values, applied along the stiffness frame) |
| `service_server/set_tcp_frame` | `diana_msgs/srv/SetTCPFrame` | `transformation` (4x4 column-major matrix, 16 values) |
| `service_server/set_stiffness_frame` | `diana_msgs/srv/SetStiffnessFrame` | `transformation` (4x4 column-major matrix, 16 values) |
| `service_server/set_force_torque_collision_behavior` | `diana_msgs/srv/SetForceTorqueCollisionBehavior` | Lower and upper thresholds of the nominal torques (7 values) and nominal forces (6 values) |
| `service_server/set_full_collision_behavior` | `diana_msgs/srv/SetFullCollisionBehavior` | Lower and upper torque (7 values) and force (6 values) thresholds for the acceleration phase and the nominal phase |
| `service_server/set_load` | `diana_msgs/srv/SetLoad` | `mass`, `center_of_mass` (3 values), `load_inertia` (3x3 column-major, 9 values) |
| `service_server/set_default_behavior` | `std_srvs/srv/Trigger` | None; sets the joint and Cartesian stiffness to the defaults of the connected model |

The response of every `diana_msgs` service is `bool success` and `string error`; the response of `set_default_behavior` is `bool success` and `string message`. See [diana_msgs](diana_msgs.md) for the `diana_msgs` type definitions.

```{warning}
Load, frame transformations, and collision thresholds directly affect the robot's torque estimation and protective-stop behavior. Set them according to your actual tooling and re-verify at conservative speed after any change.
```

### Error Recovery Action

`diana_hardware` also creates a node named `action_server` in the same process (same namespace rule as above), offering the action `action_server/error_recovery` (type `diana_msgs/action/ErrorRecovery`; goal, result, and feedback are all empty). On receiving a goal it calls `robot->automaticErrorRecovery()`: on success the goal succeeds; if a `franka::Exception` is thrown, the goal is aborted and the error is logged.

```bash
ros2 action send_goal /action_server/error_recovery diana_msgs/action/ErrorRecovery {}
```

```{important}
Automatic error recovery only clears the robot's current recoverable error; it is no substitute for finding the cause of the stop. After a collision, protective stop, or other safety-related stop, first make sure the site is safe and then recover; see [Safety Boundaries](../../../reference/safety.md).
```
