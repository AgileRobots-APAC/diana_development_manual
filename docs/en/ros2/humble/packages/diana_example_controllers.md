# `diana_example_controllers`

`diana_example_controllers` is a set of `ros2_control` example controller plugins that show how to implement joint torque, joint position/velocity, Cartesian pose/velocity, and elbow control on the Diana hardware interface, and how to read the robot model. They are meant for learning and reference, not as production controllers.

## Installation

See [Development Setup](../development.md). The source repository is [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git) (branch `humble`); this package lives in its `diana_example_controllers/` directory.

## Package Overview

The package (version `2.7.0`) builds a single controller plugin library, `diana_example_controllers`. Plugin types are registered in `diana_example_controllers.xml` with `controller_interface::ControllerInterface` as the base class; there are 12 plugin classes. All controller sources live directly under `src/` (headers under `include/diana_example_controllers/`), together with `motion_generator.cpp` (the joint trajectory generator used by the move-to-start example) and two helper headers: `robot_utils.hpp` (parses the robot name from `robot_description`) and `default_robot_behavior_utils.hpp` (default collision thresholds and the `set_default_behavior` service call).

Controller names, their types, and the gain parameters are provided by `config/controllers.yaml` of [diana_bringup](diana_bringup.md): the controller manager's `update_rate` is `1000` (Hz) and `thread_priority` is `98`.

The examples access the Cartesian pose, Cartesian velocity, and robot model interfaces through [diana_semantic_components](diana_semantic_components.md), read the force/torque interfaces through `semantic_components::ForceTorqueSensor` from `ros2_control`, and call the services of [diana_hardware](diana_hardware.md) through [diana_msgs](diana_msgs.md) and `std_srvs`. The dependencies declared in `package.xml` are `controller_interface`, `diana_msgs`, `diana_semantic_components`, `pinocchio`, `pluginlib`, `rclcpp`, `rclcpp_lifecycle`, `sensor_msgs`, `std_srvs`, and `eigen`; `CMakeLists.txt` also finds `moveit_core` and `moveit_msgs`, which the joint-impedance IK example uses to call the MoveIt IK service.

The package contains only controller plugins and no executable nodes. The tests (`test/`) load every plugin registered in `diana_example_controllers.xml` one by one, and test the gravity compensation and move-to-start examples separately.

## Launching the Examples

### Single-Arm Examples

The examples are started with `example.launch.py` of [diana_bringup](diana_bringup.md). The launch file reads the robot model and IP from a robot configuration file (by default `diana_bringup/config/diana.config.yaml`), includes `diana.launch.py` once for each robot in that file, which starts the base nodes such as `robot_state_publisher`, `ros2_control_node`, `joint_state_broadcaster`, and `diana_robot_state_broadcaster` (only when `use_fake_hardware` is not `"true"`), and then loads the controllers named in `controller_names` with `spawner`.

| Launch argument | Default | Description |
|---|---|---|
| `controller_names` | none (required) | Controllers to load, comma-separated; each name belongs to one robot in the configuration file |
| `robot_config_file` | `diana_bringup/config/diana.config.yaml` | Path to the robot configuration file |
| `robot_ips` | empty | Optional comma-separated list of IPs; when not empty it overrides `robot_ip` in the configuration file |

The robot model `robot_type` (`diana3`, `diana7`, or `diana7g2`), `robot_ip`, `namespace`, and `use_fake_hardware` all come from the configuration file. In the default file `robot_type` is `"diana3"`, `robot_ip` is `"192.168.10.75"`, `namespace` is `"NS_1"`, and `use_fake_hardware` is `"false"` (that is, a real robot is connected); change them to your own values before running:

```bash
ros2 launch diana_bringup example.launch.py controller_names:=gravity_compensation_example_controller
```

When a name in `controller_names` contains `controller`, the launch file loads it with `spawner` (parameter file `controllers.yaml`, `--controller-manager-timeout 30`), so it must be a controller name defined in `controllers.yaml`. A name without `controller` is started as an executable node of the `diana_example_controllers` package, and this package has no executable nodes.

`diana.launch.py` passes `robot_type` and `arm_prefix` as parameters to `ros2_control_node`, and the example controllers read these parameters from there. For namespaces and multi-robot usage see [diana_bringup](diana_bringup.md).

### Joint Impedance IK Example

`joint_impedance_with_ik_example_controller` needs the MoveIt `compute_ik` service, which is provided by `move_group` of [diana_moveit_config](diana_moveit_config.md). For this, [diana_bringup](diana_bringup.md) provides the dedicated launch file `joint_impedance_with_ik_example_controller.launch.py`: it includes `example.launch.py` with `controller_names:=joint_impedance_with_ik_example_controller` and includes `move_group.launch.py` of `diana_moveit_config` for each robot in the configuration file. Its only launch argument is `robot_config_file` (default `diana_bringup/config/diana.config.yaml`):

```bash
ros2 launch diana_bringup joint_impedance_with_ik_example_controller.launch.py
```

For the interfaces, parameters, and prerequisites of the controller itself, see its section below.

## Interface and Parameter Conventions

The example controllers share the following conventions.

**Interface names.** Let `<name>` be `<arm_prefix>_<robot_type>` (just `<robot_type>` when `arm_prefix` is empty, for example `diana3`). The joint interfaces are `position`, `velocity`, and `effort` under `<name>_joint1` to `<name>_joint7`; the robot time interface is `<name>/robot_time`; the robot model interfaces are `<name>/robot_model` and `<name>/robot_state`; the force/torque sensor interfaces are `force.x/y/z` and `torque.x/y/z` under `<name>_tcp`. The Cartesian pose, Cartesian velocity, and elbow interfaces come from the semantic components and get a leading `<arm_prefix>_` when `arm_prefix` is not empty. All examples are written for 7 joints.

**Common parameters.** Every example declares `arm_prefix` (string, empty by default). The gravity compensation, joint impedance, model, and move-to-start examples read the `robot_type` parameter directly; the joint position/velocity, Cartesian, and elbow examples fetch `robot_description` through the parameter service of `robot_state_publisher` during configuration and use the `name` attribute of its `<robot>` element as the robot name (in the `diana_bringup` URDF it equals `robot_type`); the joint-impedance IK example uses both. The code checks the robot model only in the move-to-start example, and checks that `robot_type` matches `robot_description` only in the model example.

**Default collision behavior and default behavior.** The joint velocity, Cartesian pose/velocity/orientation, and elbow examples call `service_server/set_full_collision_behavior` (type `diana_msgs/srv/SetFullCollisionBehavior`) during configuration, setting the collision thresholds to the defaults in the code: joint torque lower thresholds (nominal and acceleration) `25, 25, 22, 20, 19, 17, 14` Nm, upper thresholds `35, 35, 32, 30, 29, 27, 24` Nm; Cartesian lower thresholds `30, 30, 30, 25, 25, 25`, upper thresholds `40, 40, 40, 35, 35, 35` (force in N, torque in Nm). These controllers and the joint position example also call `service_server/set_default_behavior` (type `std_srvs/srv/Trigger`), which makes the hardware set the default joint and Cartesian impedance for the connected robot model; configuration fails if that service is not available within 5 seconds, does not answer within 5 seconds, or returns `success: false`. The joint-impedance IK example only calls the collision behavior service. These services are provided by the real `diana_hardware`; the joint position/velocity examples skip the calls when their `gazebo` parameter is `true`. The service names are relative, so they live in the configured `namespace` when it is not empty.

```{warning}
Except for `model_example_controller`, these controllers send torque, velocity, or position commands to the robot, and the arm really moves. Before running one, make sure the workspace is clear of people and obstacles, the emergency stop is reachable, and the robot is in a state that allows external control. Read [Safety Boundaries](../../../reference/safety.md) first; for FCI and network prerequisites see the [FCI overview](../../../fci/overview.md). Start from a conservative pose for the first run and be ready to press the emergency stop at any time.
```

```{note}
According to the header comment of `example.launch.py`, the elbow and Cartesian examples call services (for example `set_full_collision_behavior`) and use interfaces such as `robot_time` and `elbow_state`, which only the real `diana_hardware` provides. They need `use_fake_hardware` set to `"false"` and a reachable robot. With `mock_components/GenericSystem` simulated hardware, the comment recommends the joint-level examples (`gravity_compensation_example_controller`, `joint_impedance_example_controller`).
```

## Example Controllers

The table below summarizes the examples registered in `controllers.yaml`; each controller is described in detail in the sections that follow. The "Extra prerequisites" column lists what the code depends on beyond the joint interfaces; these are provided by the real `diana_hardware` (or MoveIt).

| Example controller | Description | Command interfaces | Extra prerequisites |
|---|---|---|---|
| <a href="#gravity-compensation-example-controller"><code>gravity_compensation_example_controller</code></a> | Zero-torque gravity compensation; prints the external force estimate | joint `effort` | TCP force/torque state interfaces |
| <a href="#joint-impedance-example-controller"><code>joint_impedance_example_controller</code></a> | Joint impedance law; joints 4 and 5 move periodically | joint `effort` | none |
| <a href="#joint-impedance-with-ik-example-controller"><code>joint_impedance_with_ik_example_controller</code></a> | MoveIt IK plus joint impedance law; the end effector traces an arc | joint `effort` | `compute_ik`, collision behavior service, model, pose, and `robot_time` interfaces |
| <a href="#joint-position-example-controller"><code>joint_position_example_controller</code></a> | Joint position commands with a periodic offset | joint `position` | default behavior service, `robot_time` |
| <a href="#joint-velocity-example-controller"><code>joint_velocity_example_controller</code></a> | Joint velocity commands; joints 4 and 5 move back and forth | joint `velocity` | collision behavior and default behavior services |
| <a href="#cartesian-velocity-example-controller"><code>cartesian_velocity_example_controller</code></a> | Cartesian velocity commands; back-and-forth motion in x and z | Cartesian velocity | collision behavior and default behavior services |
| <a href="#cartesian-pose-example-controller"><code>cartesian_pose_example_controller</code></a> | Cartesian pose commands; an arc in the x-z plane | Cartesian pose | collision behavior and default behavior services, pose state, `robot_time` |
| <a href="#cartesian-orientation-example-controller"><code>cartesian_orientation_example_controller</code></a> | Cartesian pose commands; periodic rotation about the x axis | Cartesian pose | collision behavior and default behavior services, pose state, `robot_time` |
| <a href="#cartesian-elbow-example-controller"><code>cartesian_elbow_example_controller</code></a> | Holds the end-effector pose while the elbow varies periodically (also registered with the same type as `cartesian_pose_elbow_example_controller`) | Cartesian pose + elbow | collision behavior and default behavior services, pose and elbow state, `robot_time` |
| <a href="#elbow-example-controller"><code>elbow_example_controller</code></a> | Moves only the elbow in velocity mode | Cartesian velocity + elbow | collision behavior and default behavior services, elbow state, `robot_time` |
| <a href="#model-example-controller"><code>model_example_controller</code></a> | Only reads and prints the robot model | none | robot model interfaces |
| <a href="#move-to-start-example-controller"><code>move_to_start_example_controller</code></a> | Smoothly moves to a start joint configuration | joint `effort` | none |

`controllers.yaml` also registers `gripper_example_controller` (type `diana_example_controllers/GripperExampleController`). It is not supported: this package has no such type, so loading it fails; see [Gripper Is Not Supported](../../overview.md).

### `gravity_compensation_example_controller`

Type `diana_example_controllers/GravityCompensationExampleController`. Writes zero torque to the `effort` interfaces of all 7 joints so that the robot's internal gravity compensation holds it in place (the arm can be pushed by hand), and logs the estimated external force and torque in the stiffness frame every 100 control cycles.

- Command interfaces: `effort` of `<name>_joint1` to `<name>_joint7`.
- State interfaces: the force/torque sensor interfaces of `<name>_tcp` (`force.x/y/z`, `torque.x/y/z`). They are declared in the `diana_hardware` xacro, so simulated hardware provides them as well.
- Parameters: `robot_type` (default `diana3`), `arm_prefix` (default empty).

```bash
ros2 launch diana_bringup example.launch.py controller_names:=gravity_compensation_example_controller
```

```{warning}
The arm is in zero-torque mode and does not actively hold its position; it moves when force is applied. Support the arm and its payload first, and keep a hand within reach of the emergency stop.
```

### `joint_impedance_example_controller`

Type `diana_example_controllers/JointImpedanceExampleController`. Outputs torque with a joint impedance law (with first-order filtered velocity) so that joints 4 and 5 move slowly back and forth with a maximum offset of π/4 rad and a period of 5 seconds (in opposite directions), while the other joints stay at their positions at activation; the motion is quite compliant.

- Command interfaces: `effort` of the 7 joints.
- State interfaces: `position` and `velocity` of the 7 joints.
- Parameters: `robot_type` (default empty), `arm_prefix`, `k_gains`, `d_gains` (7 values each, required; configuration fails if they are empty or have the wrong length). In `controllers.yaml`, `k_gains` is `50, 50, 50, 50, 20, 10, 5` and `d_gains` is `4, 4, 4, 2, 2, 2, 1`.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=joint_impedance_example_controller
```

```{warning}
This controller outputs torque and moves the arm. Make sure the motion range of joints 4 and 5 is free of obstacles.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-impedance-real-robot.webm" type="video/webm">
</video>
```

The recording above shows the robot state displayed in RViz while `joint_impedance_example_controller` runs on a real robot.

### `joint_impedance_with_ik_example_controller`

Type `diana_example_controllers/JointImpedanceWithIKExampleController`. Moves the end-effector position by a small amount along a circular arc of radius 0.1 m in the x-z plane (angle `π/16 · (1 − cos(π/5 · t))`, period 10 seconds, orientation kept at its initial value), solves inverse kinematics in every cycle through the MoveIt `compute_ik` service (OrocosKDL LMA), and outputs torque with a joint impedance law plus Coriolis compensation. The IK request uses the planning group `<name>_arm` and the reference frame `<name>_link0`.

- Command interfaces: `effort` of the 7 joints.
- State interfaces: the 16 pose states, `position`, `velocity`, and `effort` of the 7 joints, `robot_model`, `robot_state`, and `robot_time`.
- Parameters: `robot_type` (default `diana3`), `arm_prefix`, `k_gains`, `d_gains` (7 values each, required). In `controllers.yaml`, `k_gains` is `600, 600, 600, 600, 250, 150, 50` and `d_gains` is `30, 30, 30, 30, 10, 10, 5`.
- The code also reads the parameter `load_gripper`, a leftover inherited from franka_ros2 that can only be `false` (`true` is not supported); see [Gripper Is Not Supported](../../overview.md).
- During configuration it waits at most 10 seconds for both `compute_ik` and `service_server/set_full_collision_behavior` to become available; otherwise configuration fails.

Use the dedicated launch file, which also starts MoveIt:

```bash
ros2 launch diana_bringup joint_impedance_with_ik_example_controller.launch.py
```

```{warning}
This controller outputs torque and moves the arm in Cartesian space. It needs real hardware and a working `compute_ik` service.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-impedance-with-ik-real-robot.webm" type="video/webm">
</video>
```

The recording above shows `joint_impedance_with_ik_example_controller.launch.py` running on a real `diana3`.

### `joint_position_example_controller`

Type `diana_example_controllers/JointPositionExampleController`. Writes position commands to the `position` interfaces of all 7 joints: the offset `π/16 · (1 − cos(π/5 · t)) · 0.2` (at most about 0.079 rad, period 10 seconds) is added to the initial position read in the first control cycle, with joints 4 and 5 offset in the opposite direction from the others.

- Command interfaces: `position` of the 7 joints.
- State interfaces: `position` of the 7 joints, plus `robot_time` (when `gazebo` is `false`).
- Parameters: `arm_prefix`, `gazebo` (default `false`). When `gazebo` is `true`, the controller does not claim `robot_time`, accumulates time with a fixed step, and skips the default behavior service call.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=joint_position_example_controller
```

```{warning}
This controller moves all joints at the same time. Make sure the entire workspace is free of obstacles.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-position-example.webm" type="video/webm">
</video>
```

The recording above is the result of running `ros2 launch diana_bringup example.launch.py controller_names:=joint_position_example_controller`.

### `joint_velocity_example_controller`

Type `diana_example_controllers/JointVelocityExampleController`. Writes velocity commands to the `velocity` interfaces of all 7 joints: joints 4 and 5 move in opposite directions with an angular velocity of `0.05 · (1 − cos(2π/8 · t))` (at most 0.1 rad/s, period 8 seconds), changing direction every 8 seconds; the other joints have zero velocity.

- Command interfaces: `velocity` of the 7 joints.
- State interfaces: `position` and `velocity` of the 7 joints.
- Parameters: `arm_prefix`, `gazebo` (default `false`). When `gazebo` is `true`, the collision behavior and default behavior service calls are skipped. Configuration fails if `robot_description` is empty.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=joint_velocity_example_controller
```

```{warning}
This controller moves the arm through the velocity interface. Make sure the motion range of joints 4 and 5 is free of obstacles.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-velocity-example.webm" type="video/webm">
</video>
```

The recording above is the result of running `ros2 launch diana_bringup example.launch.py controller_names:=joint_velocity_example_controller`.

### `cartesian_velocity_example_controller`

Type `diana_example_controllers/CartesianVelocityExampleController`. Commands a linear velocity in x and z through the Cartesian velocity interface (direction angle π/4, speed `0.025 · (1 − cos(2π/4 · t))`, at most 0.05 m/s, changing direction every 4 seconds) with zero angular velocity.

- Command interfaces: `cartesian_velocity` under `vx`, `vy`, `vz`, `wx`, `wy`, `wz` (no elbow).
- State interfaces: none.
- Parameters: `arm_prefix`.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=cartesian_velocity_example_controller
```

```{warning}
The end effector moves back and forth in x and z. Make sure there is enough clearance around it.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-velocity-example.webm" type="video/webm">
</video>
```

The recording above is the result of running `ros2 launch diana_bringup example.launch.py controller_names:=cartesian_velocity_example_controller`.

### `cartesian_pose_example_controller`

Type `diana_example_controllers/CartesianPoseExampleController`. Uses Cartesian pose commands to move the end effector along a circular arc of radius 0.1 m in the x-z plane (angle `π/4 · (1 − cos(π/5 · t))`, at most π/2, period 10 seconds) while keeping the initial orientation. Time is taken from `robot_time`.

- Command interfaces: the 16 `cartesian_pose_command` entries (no elbow).
- State interfaces: the 16 `cartesian_pose_state` entries and `robot_time`.
- Parameters: `arm_prefix`.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=cartesian_pose_example_controller
```

```{warning}
The end effector moves about 0.1 m in each of x and z. Make sure there is enough clearance around it.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-pose-example.webm" type="video/webm">
</video>
```

The recording above is the result of running `ros2 launch diana_bringup example.launch.py controller_names:=cartesian_pose_example_controller`.

### `cartesian_orientation_example_controller`

Type `diana_example_controllers/CartesianOrientationExampleController`. Uses Cartesian pose commands to keep the end-effector position fixed while rotating its orientation about the x axis of the base frame by `π/8 · (1 − cos(π/5 · t))` (at most π/4 rad, period 10 seconds).

- Command interfaces: the 16 `cartesian_pose_command` entries.
- State interfaces: the 16 `cartesian_pose_state` entries and `robot_time`.
- Parameters: `arm_prefix`.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=cartesian_orientation_example_controller
```

```{warning}
The end-effector orientation rotates noticeably. Make sure there is enough space around the tool and cables.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-orientation-example.webm" type="video/webm">
</video>
```

The recording above is the result of running `ros2 launch diana_bringup example.launch.py controller_names:=cartesian_orientation_example_controller`.

### `cartesian_elbow_example_controller`

Type `diana_example_controllers/CartesianElbowExampleController`. Uses Cartesian pose plus elbow commands to keep the end-effector pose at its initial value while adding `π/15 · (1 − cos(π/5 · t))` (at most 2π/15 rad, period 10 seconds) to the elbow's `joint_3_position`; `joint_4_sign` stays unchanged, so only the null space moves.

In `controllers.yaml`, both `cartesian_elbow_example_controller` and `cartesian_pose_elbow_example_controller` use this type and behave identically; start either one.

- Command interfaces: the 16 `cartesian_pose_command` entries and the 2 `elbow_command` entries.
- State interfaces: the 16 `cartesian_pose_state` entries, the 2 `elbow_state` entries, and `robot_time`.
- Parameters: `arm_prefix`.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=cartesian_elbow_example_controller
```

```{warning}
The elbow swings noticeably. Make sure there is enough space around the elbow. This controller needs the elbow command interface of real hardware.
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-elbow-example.webm" type="video/webm">
</video>
```

The recording above is the result of running `ros2 launch diana_bringup example.launch.py controller_names:=cartesian_elbow_example_controller` and `ros2 launch diana_bringup example.launch.py controller_names:=elbow_example_controller`. The two behave similarly, so only one recording is shown.

### `elbow_example_controller`

Type `diana_example_controllers/ElbowExampleController`. Commands zero linear and angular velocity through the Cartesian velocity interface while varying the elbow in the same way as `cartesian_elbow_example_controller`, that is, it moves the null space in velocity mode.

- Command interfaces: the 6 `cartesian_velocity` entries and the 2 `elbow_command` entries.
- State interfaces: the 2 `elbow_state` entries and `robot_time`.
- Parameters: `arm_prefix`.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=elbow_example_controller
```

```{warning}
The elbow swings noticeably. Make sure there is enough space around the elbow. This controller needs the elbow command interface of real hardware.
```

The behavior of `elbow_example_controller` is similar to that of `cartesian_elbow_example_controller` in the previous section; see the recording there.

### `model_example_controller`

Type `diana_example_controllers/ModelExampleController`. Sends no commands. It only reads the robot model through `DianaRobotModel` and logs, at most once per second, the mass matrix, the Coriolis vector, the gravity vector, the pose of joint 4, the body Jacobian of joint 4 in the joint 4 frame, and the end-effector Jacobian in the base frame.

- Command interfaces: none.
- State interfaces: `<name>/robot_model` and `<name>/robot_state`.
- Parameters: `robot_type`, `arm_prefix` (both empty by default). If `robot_type` is empty it is resolved from `robot_description`; if it is not empty and differs from the name in `robot_description`, configuration fails; configuration also fails if neither yields a name.

```bash
ros2 launch diana_bringup example.launch.py controller_names:=model_example_controller
```

### `move_to_start_example_controller`

Type `diana_example_controllers/MoveToStartExampleController`. Outputs torque with a joint impedance law to move the arm smoothly to a start joint configuration along a synchronized trajectory generated by `MotionGenerator` (velocity and acceleration limits scaled to 0.2 of their defaults). After the trajectory ends it keeps holding the goal with the impedance law and sets the parameter `process_finished` to `true`.

- Command interfaces: `effort` of the 7 joints.
- State interfaces: `position` and `velocity` of the 7 joints.
- Parameters: `robot_type` (default empty), `arm_prefix`, `k_gains`, `d_gains` (7 values each, required), `start_joint_configuration` (default empty, meaning the default for the robot model; when not empty it must have 7 values), `process_finished` (default `false`). In `controllers.yaml`, `k_gains` is `600, 600, 600, 600, 250, 150, 50` and `d_gains` is `30, 30, 30, 20, 10, 10, 5`.
- Only `robot_type` values `diana3`, `diana7`, and `diana7g2` are supported; otherwise configuration fails. The default start configurations are:

| `robot_type` | Default start joint configuration (rad) |
|---|---|
| `diana3` | `0, -π/4, 0, 3π/4, 0, π/2, 0` |
| `diana7` | `0, -π/4, 0, 3π/4, 0, -π/2, 0` |
| `diana7g2` | `0, -π/4, 0, 3π/4, 0, π/2, 0` |

```bash
ros2 launch diana_bringup example.launch.py controller_names:=move_to_start_example_controller
```

```{warning}
The arm moves from its current pose to the start pose, and any joint along the path may move a lot. Make sure the entire workspace is free of obstacles.
```

## Writing Custom Controllers

A custom controller lists the interfaces it needs in `command_interface_configuration()` and `state_interface_configuration()`. The interfaces the Diana hardware interface actually provides are determined by `diana_hardware/ros2_control/diana_arm.ros2_control.xacro` (and the `diana_ros2_control_macros.xacro` it includes) and the hardware interface source (in the table below, `arm_prefix` is the `arm_prefix` parameter plus an underscore, or empty when there is no prefix).

| Interface | Name | Description |
| --- | --- | --- |
| Joint command | `position`, `velocity`, `effort` under `arm_prefix` + `<robot_type>_joint<1..7>` | Joint position, velocity, torque; the xacro in `diana_bringup` includes the effort command by default |
| Joint state | `position`, `velocity`, `effort` under `arm_prefix` + `<robot_type>_joint<1..7>` | Joint state |
| Cartesian velocity command | `cartesian_velocity` under `vx`, `vy`, `vz`, `wx`, `wy`, `wz` (each with `arm_prefix`) | 6 GPIO entries |
| Cartesian pose command | `cartesian_pose_command` under `0` to `15` (with `arm_prefix`) | 16 GPIO entries, a column-major 4x4 pose matrix |
| Elbow command | `elbow_command` under `joint_3_position`, `joint_4_sign` (with `arm_prefix`) | Must be claimed together with a Cartesian pose or velocity command |
| Cartesian pose state | `cartesian_pose_state` under `0` to `15` (with `arm_prefix`) | Current pose matrix |
| Elbow state | `elbow_state` under `joint_3_position`, `joint_4_sign` (with `arm_prefix`) | Current elbow configuration |
| Robot state and model | `robot_state`, `robot_model`, `robot_time` under `arm_prefix` + `<robot_type>` | Full robot state, dynamic model handle, and robot time |
| Force/torque sensor | `force.x`, `force.y`, `force.z`, `torque.x`, `torque.y`, `torque.z` under `arm_prefix` + `<robot_type>_tcp` | Estimated external force and torque in the stiffness frame |

```{important}
The state interfaces `robot_state`, `robot_model`, `robot_time`, `cartesian_pose_state`, and `elbow_state` are not declared in the xacro; `diana_hardware/DianaHardwareInterface` exports them in code, and it also implements the actual behavior of the elbow and Cartesian GPIO commands. Simulated hardware (`mock_components/GenericSystem`) only provides the joint, GPIO command, and force/torque interfaces declared in the xacro, so controllers that depend on the state interfaces above or on hardware services can only run on real hardware. For hardware interface details see [diana_hardware](diana_hardware.md).
```

```{important}
Handle-type interfaces such as `robot_state` and `robot_model` cannot be used directly as plain `double` values, and it is not recommended to assemble the names of the pose, elbow, and model interfaces yourself. Use the semantic components from `diana_semantic_components` (`DianaRobotState`, `DianaRobotModel`, `DianaCartesianPoseInterface`, `DianaCartesianVelocityInterface`); they generate the interface names and read and write the data, which is how the example controllers do it. See [diana_semantic_components](diana_semantic_components.md). Robot state is also available as topics through [diana_robot_state_broadcaster](diana_robot_state_broadcaster.md).
```

When writing one, follow the approach of the example controllers:

- declare parameters such as `arm_prefix` with `auto_declare` in `on_init()` and read them in `on_configure()`;
- resolve the robot name from the `robot_description` parameter of `robot_state_publisher` (`robot_utils::getRobotNameFromDescription()`), so that interface names match the loaded model;
- bind interfaces with the semantic component's `assign_loaned_*_interfaces()` in `on_activate()` and call `release_interfaces()` in `on_deactivate()`;
- to set non-realtime parameters such as the collision behavior, call the `service_server/...` services in `on_configure()` (you can reuse `DefaultRobotBehavior::getDefaultCollisionBehaviorRequest()` and `DefaultRobotBehavior::setDefaultBehavior()` from `default_robot_behavior_utils.hpp`);
- claim each type of command interface as a complete set (7 joints, 6 Cartesian velocities, 16 pose entries, or 2 elbow entries); the hardware rejects the switch if only part of a set is claimed. `diana_hardware` runs only one control mode at a time, so avoid designs in which several controllers claim command interfaces of different modes.

```{note}
This package is adapted from franka_ros2, whose source carries the Franka Robotics GmbH copyright notice (Copyright (c) 2023 Franka Robotics GmbH, Apache License 2.0); the adapted parts are Copyright (c) 2026 Agile Robots SE. See "License and Third-Party Notices" in the [Manual Overview](/about/overview.md).
```
