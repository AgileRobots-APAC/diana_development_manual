# Example Controllers

Package name: `diana_example_controllers`

`diana_example_controllers` is a set of `ros2_control` example controller plugins. They show how to implement joint torque, joint position/velocity, Cartesian pose/velocity, Cartesian impedance, and elbow control on the Diana hardware interface, and how to read the robot model. They are meant for learning and reference, not as production controllers.

```{note}
This package is adapted from `franka_ros2` by Franka Robotics. See the NOTICE page of this manual for the third-party notice.
```

## Installation

See [Development Setup](../development.md). The source repository is [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git) (branch `jazzy`); this package is in its `diana_example_controllers/` directory.

## Package Overview

The package builds a single controller plugin library, `diana_example_controllers`. Plugin types are registered in `diana_example_controllers.xml`, with `controller_interface::ControllerInterface` as the base class. The single-arm controllers live in `src/diana/`, the dual-arm controller in `src/diana_duo/`. Controller names, their types, and the gain parameters are provided by `config/controllers.yaml` of [diana_bringup](diana_bringup.md): the controller manager's `update_rate` is `1000` (Hz) and `thread_priority` is `97`.

The examples access the Cartesian pose, Cartesian velocity, and robot model interfaces through [diana_semantic_components](diana_semantic_components.md), read the force/torque interfaces through `semantic_components::ForceTorqueSensor` from `ros2_control`, and call services of [diana_hardware](diana_hardware.md) through [diana_msgs](diana_msgs.md) and `std_srvs`. The joint-impedance IK example calls the MoveIt inverse kinematics service through `moveit_msgs`; the package also depends on `eigen` and `tinyxml2` (used to parse `robot_description`).

The package contains only controller plugins and no executable nodes.

## Starting the Example Controllers

### Single-Arm Examples

Single-arm examples are started with `diana.example_controllers.launch.py` of [diana_bringup](diana_bringup.md). The launch file reads the model and IP from a robot configuration file (by default `diana_bringup/config/diana.config.yaml`), includes `diana.launch.py` once per robot in the configuration file to start the basic nodes (robot description, `ros2_control_node`, `joint_state_broadcaster`, `diana_robot_state_broadcaster` when supported, and so on), and then loads the controllers given in `controller_names` with a `spawner`.

| Launch argument | Default | Description |
|---|---|---|
| `controller_names` | none (required) | Controller names to load; separate several names with commas, one name per robot entry of the configuration file; if the count differs, a warning is printed and the first name is used for all robots |
| `robot_config_file` | `diana.config.yaml` | Configuration file name (looked up in `diana_bringup/config/`) or full path |
| `controllers_yaml` | `diana_bringup/config/controllers.yaml` | Controller parameter file; can be replaced with your own file |
| `robot_ips` | empty | Optional comma-separated IP list; when not empty it overrides `robot_ip` in the configuration file |

The model `robot_type` (`diana3`, `diana7`, or `diana7g2`) and `robot_ip` both come from the configuration file, so you must set them to your own values before running. It is best to copy the default file and edit the copy:

```bash
cp $(ros2 pkg prefix diana_bringup)/share/diana_bringup/config/diana.config.yaml ~/diana_ros2_ws/my_robot.config.yaml
```

In the copy, set at least `robot_type` and `robot_ip`. In the default file `use_fake_hardware` is `"false"`, which connects to a real robot (boolean values must be quoted); keep the other keys as they are in the default file. Then start with the command below, replacing `<controller-name>` with a name from the sections that follow:

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=<controller-name>
```

The default IP of a Diana robot is `192.168.10.75` (the A network port of the controller). If the `namespace` key of the configuration file is not empty, the controllers, services, and topics live in that namespace; see the next section.

Every name in `controller_names` is loaded by the `spawner` with `--param-file <controllers_yaml>`, so it must be a controller name defined in `controllers.yaml`.

### Joint Impedance IK Example

`joint_impedance_with_ik_example_controller` needs the MoveIt `compute_ik` service, which is provided by `move_group` of [diana_moveit_config](diana_moveit_config.md). For this, [diana_bringup](diana_bringup.md) provides the dedicated launch file `diana.joint_impedance_with_ik_example_controller.launch.py`: it includes `diana.example_controllers.launch.py` with `controller_names:=joint_impedance_with_ik_example_controller` and includes `move_group.launch.py` of `diana_moveit_config` for every robot in the configuration file. Its only launch argument is `robot_config_file` (default `diana.config.yaml`):

```bash
ros2 launch diana_bringup diana.joint_impedance_with_ik_example_controller.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml
```

The interfaces, parameters, and requirements of the controller itself are described in its own section below.

### Diana Duo Example

The dual-arm example `diana_duo_joint_impedance_example_controller` is started with `diana_duo.launch.py`:

| Launch argument | Default | Description |
|---|---|---|
| `robot_config_file` | `diana_bringup/config/diana_duo.config.yaml` | Dual-arm configuration file name (looked up in `diana_bringup/config/`) or full path |
| `controllers_yaml` | `diana_bringup/config/controllers.yaml` | Controller parameter file |
| `controller_name` | empty | Controller to load (singular, only one controller is loaded); when empty, only the robots and state broadcasting are started |
| `use_rviz` | empty | When not empty, overrides `use_rviz` from the configuration file |

```bash
ros2 launch diana_bringup diana_duo.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_duo.config.yaml \
    controller_name:=diana_duo_joint_impedance_example_controller
```

In the dual-arm configuration file, `robot_types`, `arm_prefixes`, and `robot_ips` are stringified lists with exactly two entries each (for example `"['diana7g2','diana7g2']"`), the values of `arm_prefixes` must be unique, the models must be `diana3`, `diana7`, or `diana7g2`, and the two arms may be of different models. You must set your own models and IPs before running. `diana_duo.launch.py` also starts `self_collision_node` of [diana_selfcollision](diana_selfcollision.md), which publishes the `collision_detected` topic required by the dual-arm example.

## Interface and Parameter Conventions

The example controllers share the conventions below.

**Interface names.** Let `<name>` be `<arm_prefix>_<robot_type>` (just `<robot_type>`, for example `diana7`, when `arm_prefix` is empty). Joint interfaces are `position`, `velocity`, and `effort` under `<name>_joint1` to `<name>_joint7`; the robot time interface is `<name>/robot_time`; the robot model interfaces are `<name>/robot_model` and `<name>/robot_state`. The Cartesian pose, Cartesian velocity, and elbow interfaces come from the semantic components and are named as follows (with `<arm_prefix>_` prepended when `arm_prefix` is not empty):

| Interface | Name |
|---|---|
| Pose command (16) | `0/cartesian_pose_command` to `15/cartesian_pose_command` |
| Pose state (16) | `0/cartesian_pose_state` to `15/cartesian_pose_state` |
| Velocity command (6) | `cartesian_velocity` under `vx`, `vy`, `vz`, `wx`, `wy`, `wz` |
| Elbow command (2) | `joint_3_position/elbow_command`, `joint_4_sign/elbow_command` |
| Elbow state (2) | `joint_3_position/elbow_state`, `joint_4_sign/elbow_state` |

All examples are written for 7 joints.

**Common parameters.** `arm_prefix` (string, default empty) exists on almost every controller. `robot_type`, `arm_prefix`, and the unsupported `load_gripper` (see [Gripper Is Not Supported](../../overview.md)) are set as parameters on `ros2_control_node` by `diana.launch.py`. Some controllers read `robot_type` directly, while others resolve the robot name (the `name` attribute of the `<robot>` element) from the `robot_description` parameter of `robot_state_publisher` during configuration, so the model must match the loaded description. Parameters specific to a controller are given in its section.

**Namespaces.** Services called by the controllers use relative names, for example `service_server/set_full_collision_behavior`; this is the name as is when `namespace` in the configuration file is empty, and `/<namespace>/service_server/set_full_collision_behavior` otherwise. The same applies to the `collision_detected` topic subscribed by `diana_duo_joint_impedance_example_controller`.

**Default collision behavior and default behavior.** The Cartesian pose/velocity, elbow, joint velocity, and joint-impedance IK examples call `service_server/set_full_collision_behavior` (type `diana_msgs/srv/SetFullCollisionBehavior`) during configuration and set the collision thresholds to the defaults in the code: lower joint torque thresholds (nominal and acceleration) `25, 25, 22, 20, 19, 17, 14` Nm and upper thresholds `35, 35, 32, 30, 29, 27, 24` Nm; lower Cartesian force/torque thresholds `30, 30, 30, 25, 25, 25` and upper thresholds `40, 40, 40, 35, 35, 35` (N for forces, Nm for torques). Except for the joint-impedance IK example, these controllers and the joint position example also call `service_server/set_default_behavior` (type `std_srvs/srv/Trigger`), which makes the hardware set the default joint and Cartesian impedance for the connected model; configuration fails if this service is not available within 5 seconds, does not respond within 5 seconds, or returns `success: false`. These services are provided by the real `diana_hardware` (node `service_server`); if they are not available, configuration cannot complete and the controller is not activated.

```{warning}
Except for `model_example_controller`, these examples send torque, velocity, or position commands to the robot, and the arm really moves. Before running one, make sure the workspace is clear of people and obstacles, the emergency stop is reachable, and the robot is in a state that allows external control. Read [Safety Boundaries](../../../reference/safety.md) first; for FCI and network prerequisites see the [FCI overview](../../../fci/overview.md). Start from a conservative pose for the first run and be ready to press the emergency stop at any time.
```

## Controller List

The table below summarizes all examples; details are in the sections that follow. The "Extra requirements" column lists what the code depends on beyond the joint interfaces; these are provided by the real `diana_hardware` (or MoveIt, or the self-collision node).

| Example controller | Description | Command interfaces | Extra requirements |
|---|---|---|---|
| <a href="#gravity-compensation-example-controller"><code>gravity_compensation_example_controller</code></a> | Zero-torque gravity compensation, prints the external wrench estimate | Joint `effort` | TCP force/torque state interfaces |
| <a href="#joint-impedance-example-controller"><code>joint_impedance_example_controller</code></a> | Joint impedance law, joints 4 and 5 move periodically | Joint `effort` | None |
| <a href="#joint-impedance-with-ik-example-controller"><code>joint_impedance_with_ik_example_controller</code></a> | MoveIt inverse kinematics + joint impedance law, end effector draws an arc | Joint `effort` | `compute_ik`, collision behavior service, model and pose interfaces |
| <a href="#joint-position-example-controller"><code>joint_position_example_controller</code></a> | Joint position commands, periodic offset | Joint `position` | Default behavior service, `robot_time` |
| <a href="#joint-velocity-example-controller"><code>joint_velocity_example_controller</code></a> | Joint velocity commands, joints 4 and 5 oscillate | Joint `velocity` | Collision behavior and default behavior services |
| <a href="#cartesian-velocity-example-controller"><code>cartesian_velocity_example_controller</code></a> | Cartesian velocity commands, oscillation in x and z | Cartesian velocity | Collision behavior and default behavior services |
| <a href="#cartesian-pose-example-controller"><code>cartesian_pose_example_controller</code></a> | Cartesian pose commands, arc in the x-z plane | Cartesian pose | Collision behavior and default behavior services, `robot_time` |
| <a href="#cartesian-orientation-example-controller"><code>cartesian_orientation_example_controller</code></a> | Cartesian pose commands, orientation rotates periodically about x | Cartesian pose | Collision behavior and default behavior services, `robot_time` |
| <a href="#cartesian-pose-elbow-example-controller"><code>cartesian_pose_elbow_example_controller</code></a> | Holds the end-effector pose, elbow varies periodically | Cartesian pose + elbow | Collision behavior and default behavior services, `robot_time` |
| <a href="#elbow-example-controller"><code>elbow_example_controller</code></a> | Moves only the elbow, in velocity mode | Cartesian velocity + elbow | Collision behavior and default behavior services, `robot_time` |
| <a href="#cartesian-impedance-example-controller"><code>cartesian_impedance_example_controller</code></a> | Cartesian impedance law, end effector follows an arc; target and stiffness can be changed online | Joint `effort` | Pose state interfaces, robot model interfaces |
| <a href="#model-example-controller"><code>model_example_controller</code></a> | Reads and prints the robot model only | None | Robot model interfaces |
| <a href="#move-to-start-example-controller"><code>move_to_start_example_controller</code></a> | Smoothly moves to a start joint configuration | Joint `effort` | None |
| <a href="#diana-duo-joint-impedance-example-controller"><code>diana_duo_joint_impedance_example_controller</code></a> | Dual-arm joint impedance, joints 4 and 5 of both arms move periodically | Joint `effort` of both arms | `collision_detected` topic |

### `gravity_compensation_example_controller`

Type `diana_example_controllers/GravityCompensationExampleController`. It only writes zero torque to the `effort` interfaces of the 7 joints so that the robot just compensates its own weight, and prints the external force and torque estimate in the stiffness frame once every 1000 control cycles.

- Command interfaces: `effort` of `<name>_joint1` to `<name>_joint7`.
- State interfaces: the force/torque sensor interfaces of `<name>_tcp` (`force.x/y/z`, `torque.x/y/z`).
- Parameters: `robot_type`, `arm_prefix` (both default empty). The model and prefix are resolved during configuration from the `robot_description` supplied by the controller manager (the `robot_type` and `prefix` parameters of `<hardware>` under `<ros2_control>`); the description must contain exactly one `ros2_control` component and the model must be `diana3`, `diana7`, or `diana7g2`. When the two parameters are not empty they must match the resolved values, otherwise configuration fails. `controllers.yaml` sets both to empty.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=gravity_compensation_example_controller
```

```{warning}
The arm is in zero-torque mode and does not actively hold its position; it moves when pushed. Support the arm and the end load first, and keep a hand within reach of the emergency stop.
```

### `joint_impedance_example_controller`

Type `diana_example_controllers/JointImpedanceExampleController`. It outputs torques with a joint impedance law so that joints 4 and 5 move slowly back and forth with a maximum offset of about π/4 rad and a period of 5 seconds (in opposite directions), while the other joints stay at their initial positions from activation. The overall behavior is compliant.

- Command interfaces: `effort` of the 7 joints.
- State interfaces: `position` and `velocity` of the 7 joints.
- Parameters: `robot_type`, `arm_prefix`, `k_gains`, `d_gains` (7 values each; they must be set, and configuration fails if they are empty or have the wrong length). In `controllers.yaml`, `k_gains` is `50, 50, 50, 50, 20, 10, 5` and `d_gains` is `4, 4, 4, 2, 2, 2, 1`.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=joint_impedance_example_controller
```

```{warning}
This controller outputs torques and moves the arm. Make sure there are no obstacles within the range of motion of joints 4 and 5.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-impedance-real-robot.webm" type="video/webm">
</video>
```

The recording above shows the robot state displayed in RViz while `joint_impedance_example_controller` runs on a real robot.

### `joint_impedance_with_ik_example_controller`

Type `diana_example_controllers/JointImpedanceWithIKExampleController`. It moves the end-effector position along an arc of radius 0.1 m in the x-z plane (period 10 seconds) while keeping the orientation unchanged. In every control cycle it asynchronously asks the MoveIt `compute_ik` service (`moveit_msgs/srv/GetPositionIK`) for a joint solution of the target pose, and outputs torques with a joint impedance law plus Coriolis compensation; no command is written before the first solution arrives. The request uses the planning group `<name>_arm` and the pose reference frame `<name>_link0`.

- Command interfaces: `effort` of the 7 joints.
- State interfaces: the 16 Cartesian pose state interfaces, `position`, `velocity`, and `effort` of the 7 joints, the robot model interfaces, and `robot_time`.
- Parameters: `robot_type` (default `diana3`), `arm_prefix`, `k_gains`, `d_gains`, and the parameter `load_gripper`, a leftover inherited from franka_ros2 (can only be `false`, the default; `true` is not supported; see [Gripper Is Not Supported](../../overview.md)). Both the code defaults and the values in `controllers.yaml` for `k_gains` and `d_gains` are `600, 600, 600, 600, 250, 150, 50` and `30, 30, 30, 30, 10, 10, 5`.
- Requirements: during configuration the controller waits for the `compute_ik` and `service_server/set_full_collision_behavior` services for about 10 seconds at most; on timeout configuration ends with an error and suggests starting the example with `diana.joint_impedance_with_ik_example_controller.launch.py`. The solver can be replaced in `kinematics.yaml` of [diana_moveit_config](diana_moveit_config.md).

```bash
ros2 launch diana_bringup diana.joint_impedance_with_ik_example_controller.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml
```

```{warning}
This controller outputs torques and moves the arm in Cartesian space; it needs real hardware and a working `compute_ik` service. When an inverse kinematics request fails, the controller keeps using the last joint solution it received and logs a warning at most once per second.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-impedance-with-ik-real-robot.webm" type="video/webm">
</video>
```

The recording above shows `joint_impedance_with_ik_example_controller` running on a real `diana3`.

### `joint_position_example_controller`

Type `diana_example_controllers/JointPositionExampleController`. It writes position commands to the `position` interfaces of the 7 joints: a slow periodic offset (at most about π/40 rad, period 10 seconds) is added to the initial positions at activation, with joints 4 and 5 offset in the opposite direction to the other joints.

- Command interfaces: `position` of the 7 joints.
- State interfaces: `position` of the 7 joints and `robot_time`.
- Parameters: `arm_prefix`; `gazebo` (boolean, default `false`): when `true`, `robot_time` is not read and time is accumulated at 1 ms per cycle instead, and the default behavior service is not called; for use in simulation.
- When `gazebo` is `false`, the default behavior service is called during configuration.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=joint_position_example_controller
```

```{warning}
This controller moves all joints at the same time. Make sure the whole workspace is free of obstacles.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-position-example.webm" type="video/webm">
</video>
```

The recording above shows `joint_position_example_controller` running.

### `joint_velocity_example_controller`

Type `diana_example_controllers/JointVelocityExampleController`. It writes velocity commands to the `velocity` interfaces of the 7 joints: joints 4 and 5 move with a peak angular velocity of 0.1 rad/s and a period of 8 seconds (in opposite directions), reversing direction every period, and the other joints have zero velocity.

- Command interfaces: `velocity` of the 7 joints.
- State interfaces: `position` and `velocity` of the 7 joints.
- Parameters: `arm_prefix`; `gazebo` (boolean, default `false`): when `true`, the collision behavior and default behavior services are not called.
- When `gazebo` is `false`, the default collision behavior is set and the default behavior service is called during configuration.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=joint_velocity_example_controller
```

```{warning}
This controller moves the arm through the velocity interface. Make sure there are no obstacles within the range of motion of joints 4 and 5.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-velocity-example.webm" type="video/webm">
</video>
```

The recording above shows `joint_velocity_example_controller` running.

### `cartesian_velocity_example_controller`

Type `diana_example_controllers/CartesianVelocityExampleController`. It gives a linear velocity in the x and z directions through the Cartesian velocity interface: direction angle π/4, peak 0.05 m/s, period 4 seconds, reversing every period. The angular velocity is zero and the elbow interfaces are not used.

- Command interfaces: `cartesian_velocity` of `vx`, `vy`, `vz`, `wx`, `wy`, `wz`.
- State interfaces: none.
- Parameters: `arm_prefix`. The default collision behavior is set and the default behavior service is called during configuration.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=cartesian_velocity_example_controller
```

```{warning}
The end effector oscillates in the x and z directions. Make sure there is enough clearance around it.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-velocity-example.webm" type="video/webm">
</video>
```

The recording above shows `cartesian_velocity_example_controller` running.

### `cartesian_pose_example_controller`

Type `diana_example_controllers/CartesianPoseExampleController`. It moves the end effector along an arc of radius 0.1 m in the x-z plane (period 10 seconds) through Cartesian pose commands, keeping the orientation it had at activation.

- Command interfaces: the 16 Cartesian pose command interfaces.
- State interfaces: the 16 Cartesian pose state interfaces and `robot_time`.
- Parameters: `arm_prefix`. The default collision behavior is set and the default behavior service is called during configuration.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=cartesian_pose_example_controller
```

```{warning}
The end effector moves by about 0.1 m in x and z. Make sure there is enough clearance around it.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-pose-example.webm" type="video/webm">
</video>
```

The recording above shows `cartesian_pose_example_controller` running.

### `cartesian_orientation_example_controller`

Type `diana_example_controllers/CartesianOrientationExampleController`. It keeps the end-effector position fixed through Cartesian pose commands and rotates the orientation periodically about the x axis of the base frame, by at most about π/4 rad with a period of 10 seconds.

- Command interfaces: the 16 Cartesian pose command interfaces.
- State interfaces: the 16 Cartesian pose state interfaces and `robot_time`.
- Parameters: `arm_prefix`. The default collision behavior is set and the default behavior service is called during configuration.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=cartesian_orientation_example_controller
```

```{warning}
The end-effector orientation changes noticeably. Make sure there is enough space around the tool and cables.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-orientation-example.webm" type="video/webm">
</video>
```

The recording above shows `cartesian_orientation_example_controller` running.

### `cartesian_pose_elbow_example_controller`

Type `diana_example_controllers/CartesianElbowExampleController` (source file `src/diana/cartesian_elbow_example_controller.cpp`), registered in `controllers.yaml` under the name `cartesian_pose_elbow_example_controller`. It keeps the end-effector pose fixed through Cartesian pose commands while the elbow (`joint_3_position`) varies periodically around its initial value (at most about 2π/15 rad, period 10 seconds); in other words, only the nullspace moves.

- Command interfaces: the 16 Cartesian pose command interfaces and the 2 elbow command interfaces.
- State interfaces: the 16 Cartesian pose state interfaces, the 2 elbow state interfaces, and `robot_time`.
- Parameters: `arm_prefix`. The default collision behavior is set and the default behavior service is called during configuration.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=cartesian_pose_elbow_example_controller
```

```{warning}
The elbow swings noticeably. Make sure there is enough space around the elbow. This controller needs the elbow command interfaces of the real hardware.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-elbow-example.webm" type="video/webm">
</video>
```

The recording above shows `cartesian_pose_elbow_example_controller` running.

### `elbow_example_controller`

Type `diana_example_controllers/ElbowExampleController`. It gives zero linear and angular velocity through the Cartesian velocity interface while the elbow position follows the same periodic variation as `cartesian_pose_elbow_example_controller`; that is, it moves the nullspace in velocity mode.

- Command interfaces: the 6 Cartesian velocity command interfaces and the 2 elbow command interfaces.
- State interfaces: the 2 elbow state interfaces and `robot_time`.
- Parameters: `arm_prefix`. The default collision behavior is set and the default behavior service is called during configuration.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=elbow_example_controller
```

```{warning}
The elbow swings noticeably. Make sure there is enough space around the elbow. This controller needs the elbow command interfaces of the real hardware.
```

The behavior of `elbow_example_controller` is similar to that of `cartesian_pose_elbow_example_controller` in the previous section; see the recording there.

### `cartesian_impedance_example_controller`

Type `diana_example_controllers/CartesianImpedanceExampleController`. It outputs joint torques with a Cartesian impedance law plus nullspace joint stiffness and Coriolis compensation: the task torque is `Jᵀ(−K·e − D·J·dq)`, where `J` is the end-effector Jacobian with respect to the base frame and the damping is chosen as critical damping `2·√k`; the nullspace term pulls the joints back to their positions at activation. A built-in demo motion moves the target position along an arc of radius 0.1 m in the x-z plane (period 10 seconds) while the target orientation stays unchanged. Stiffness, nullspace stiffness, and target pose move smoothly toward new values with a factor of 0.005 per cycle. This controller does not call the collision behavior or default behavior services.

- Command interfaces: `effort` of the 7 joints.
- State interfaces: `position` and `velocity` of the 7 joints, the 16 Cartesian pose state interfaces, and the robot model interfaces.
- Parameters:

| Parameter | Default | Description |
|---|---|---|
| `robot_type` | empty | Must be `diana3`, `diana7`, or `diana7g2`, otherwise configuration fails |
| `arm_prefix` | empty | Arm prefix |
| `translational_stiffness` | `150.0` | Translational stiffness in x, y, and z |
| `rotational_stiffness` | `10.0` | Rotational stiffness about x, y, and z |
| `nullspace_stiffness` | `20.0` | Nullspace joint stiffness; can be changed at runtime with `ros2 param set` and must be finite and non-negative |

- Topics and services (relative to the controller node, that is `/[<namespace>/]cartesian_impedance_example_controller/...`):

| Name | Type | Description |
|---|---|---|
| `~/equilibrium_pose` | subscription, `geometry_msgs/msg/PoseStamped` | New target pose; discarded when the quaternion norm is close to 0 |
| `~/set_cartesian_stiffness` | service, `diana_msgs/srv/SetCartesianStiffness` | Sets 6 stiffness values (x, y, z, roll, pitch, yaw); they must be finite and non-negative, otherwise `success: false` is returned |

The built-in demo motion rewrites the target position in every control cycle, so a position set through `~/equilibrium_pose` is overwritten in the next cycle; only its orientation is kept as the new target orientation.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=cartesian_impedance_example_controller
```

```{warning}
This controller outputs torques; the end effector moves by about 0.1 m in x and z and yields compliantly to external forces. Make sure there is enough clearance around it, and before changing the stiffness or target orientation, make sure the new values suit the current situation.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-cartesian-impedance.webm" type="video/webm">
</video>
```

The recording above shows `cartesian_impedance_example_controller` running.

### `model_example_controller`

Type `diana_example_controllers/ModelExampleController`. It sends no commands and only reads the robot model interfaces. About once per second it prints the mass matrix, the Coriolis vector, the gravity vector, the pose of joint 4, the body Jacobian of joint 4, and the end-effector Jacobian with respect to the base frame, demonstrating the `DianaRobotModel` semantic component.

- Command interfaces: none.
- State interfaces: `<name>/robot_model` and `<name>/robot_state`.
- Parameters: `robot_type`, `arm_prefix` (both default empty). When `robot_type` is empty it is resolved from the `robot_description` of `robot_state_publisher`; when it is set but does not match that description, configuration fails; configuration also fails if neither yields a value.

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=model_example_controller
```

### `move_to_start_example_controller`

Type `diana_example_controllers/MoveToStartExampleController`. It outputs torques with a joint impedance law and smoothly moves the arm to a start joint configuration. The motion is generated by `MotionGenerator`, with velocity and acceleration limits at 0.2 times the maximum. When the goal is reached it sets the parameter `process_finished` to `true`; the controller stays active and keeps holding the goal position with the joint impedance law.

- Command interfaces: `effort` of the 7 joints.
- State interfaces: `position` and `velocity` of the 7 joints.
- Parameters:

| Parameter | Default | Description |
|---|---|---|
| `robot_type` | empty | Robot model, used to build the interface names and to select the default goal joint angles; must be `diana3`, `diana7`, or `diana7g2`, otherwise configuration fails |
| `arm_prefix` | empty | Arm prefix |
| `k_gains`, `d_gains` | empty, must be set | 7 values each; in `controllers.yaml` they are `600, 600, 600, 600, 250, 150, 50` and `30, 30, 30, 20, 10, 10, 5` |
| `start_joint_configuration` | empty | Goal joint angles (rad, 7 values); when empty, a per-model default is used: `0, -π/4, 0, 3π/4, 0, π/2, 0` for `diana3` and `diana7g2`, `0, -π/4, 0, 3π/4, 0, -π/2, 0` for `diana7` |
| `process_finished` | `false` | Set to `true` by the controller when the motion has finished |

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_robot.config.yaml \
    robot_ips:=192.168.10.75 \
    controller_names:=move_to_start_example_controller
```

```{warning}
The arm moves from its current pose to the goal pose, and any joint may move a large distance. Make sure the whole workspace is free of obstacles. The default goal joint angles are fixed values in the code; confirm they suit your workspace before running and set `start_joint_configuration` in `controllers.yaml` if needed.
```

```{figure} ../../../../_static/images/ros2-jazzy-move-to-start.png
:alt: RViz showing the `diana3` at the start joint configuration
:width: 100%

RViz showing a `diana3` after `move_to_start_example_controller` has moved it to the start joint configuration.
```

### `diana_duo_joint_impedance_example_controller`

Type `diana_example_controllers/DianaDuoJointImpedanceExampleController`. It runs the joint impedance law on both arms of a dual-arm system at the same time; joints 4 and 5 of each arm follow the same periodic motion as in `joint_impedance_example_controller`. The controller also subscribes to `collision_detected` (`std_msgs/msg/Bool`, `SensorDataQoS`) and treats it as the result of self-collision checking: at activation it waits up to 10 seconds for a publisher and fails to activate if there is none; while running, receiving no message for more than 0.5 seconds or receiving `true` makes the controller return an error and stop.

- Command interfaces: `effort` of 7 joints per arm, named `<arm_prefix>_<robot_type>_joint<i>/effort`.
- State interfaces: `position` and `velocity` of 7 joints per arm.
- Parameters: `robot_types`, `arm_prefixes` (string arrays, set by `diana_duo.launch.py` from the configuration file; `robot_types` must have exactly 2 entries); `k_gains`, `d_gains` (with 7 values each they are shared by both arms; with 14 values each, the first 7 apply to the first arm and the last 7 to the second; both must have the same length). In `controllers.yaml`, `k_gains` is `24, 24, 24, 24, 10, 6, 2`, `d_gains` is `2, 2, 2, 1, 1, 1, 0.5`, and `update_rate` is `1000`.
- Requirements: the `collision_detected` topic needs a publisher; `diana_duo.launch.py` starts `self_collision_node` of [diana_selfcollision](diana_selfcollision.md) as that publisher. The topic name is relative, so it must be in the same namespace as the controller.

```bash
ros2 launch diana_bringup diana_duo.launch.py \
    robot_config_file:=$HOME/diana_ros2_ws/my_duo.config.yaml \
    controller_name:=diana_duo_joint_impedance_example_controller
```

```{warning}
Both arms move at the same time. Make sure there are no people or obstacles in the workspace of each arm and between the two arms. The controller cannot be activated without a self-collision publisher.
```
