# Robot Description

Package name: `diana_description`

## Installation

````{only} ros2_jazzy
See the [Humble Development Setup](humble/development.md) or the [Jazzy Development Setup](jazzy/development.md). `diana_description` is not part of the `diana_ros2` main source; it is fetched together with the other dependencies when `dependency.repos` is imported with `vcs import` as described in Development Setup.
````

````{only} not ros2_jazzy
See the [Humble Development Setup](humble/development.md). `diana_description` is not part of the `diana_ros2` main source; it is fetched together with the other dependencies when `dependency.repos` is imported with `vcs import` as described in Development Setup.
````

## Package Overview

`diana_description` provides the 3D models and robot parameters of Diana robots, for visualization, simulation, and generating the URDF and SRDF of a robot. It contains only description content: xacro, meshes, yaml parameters, launch files, and RViz configurations.

````{only} ros2_jazzy
`diana_description` is a separate, external package ([diana_description](https://github.com/AgileRobots-APAC/diana_description.git)). It does not ship with the `diana_ros2` source ([diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git)). The `humble` branch imports tag `0.2.3` through `dependency.repos` in the source root and the `jazzy` branch imports tag `0.2.1`. 0.2.3 only updates the inertial parameters of diana3 and diana7g2 and adds one collision-check exception to the Duo SRDF, so this page applies to both versions. The package is licensed under the Apache License 2.0. Both distributions share this one description; the few differences are marked where they occur.
````

````{only} not ros2_jazzy
`diana_description` is a separate, external package ([diana_description](https://github.com/AgileRobots-APAC/diana_description.git)). It does not ship with the `diana_ros2` source ([diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git)). The `humble` branch imports it through `dependency.repos` in the source root (tag `0.2.3`), and this page describes that version. The package is licensed under the Apache License 2.0.
````

````{only} ros2_jazzy
`diana_bringup`, `diana_moveit_config`, `diana_gazebo_bringup` (and `diana_selfcollision` in Jazzy) all obtain the robot model from this package; see the section "Use by Other Packages" on this page.
````

````{only} not ros2_jazzy
`diana_bringup`, `diana_moveit_config`, and `diana_gazebo_bringup` all obtain the robot model from this package; see the section "Use by Other Packages" on this page.
````

## Supported Robot Models

| `robot_type` | Description | Directory |
| --- | --- | --- |
| `diana3` | Diana3 | `robots/diana3/` |
| `diana7` | Diana7 | `robots/diana7/` |
| `diana7g2` | Diana7G2 | `robots/diana7g2/` |
| `diana3_duo`, `diana7_duo`, `diana7g2_duo` | Diana Duo: two arms on one dual-arm mount, one directory per arm model | `robots/<model>_duo/` |

````{only} ros2_jazzy
All three single-arm models have 7 revolute joints (`joint1` to `joint7`). `robot_type` must match the robot on site and must be passed explicitly in every command. The Diana Duo entries can be expanded directly with xacro; the Jazzy branch of `diana_ros2` has matching launch files and control configuration, the Humble branch does not.
````

````{only} not ros2_jazzy
All three single-arm models have 7 revolute joints (`joint1` to `joint7`). `robot_type` must match the robot on site and must be passed explicitly in every command. The Diana Duo entries can be expanded directly with xacro, but `diana_ros2` Humble has no matching launch files or control configuration.
````

## Package Contents

::::{list-table}
:header-rows: 1
:widths: 26 74

* - Directory
  - Content
* - `robots/<model>/`
  - Entry xacro of a single-arm model (`<model>.urdf.xacro`, `<model>.srdf.xacro`) and the yaml parameter files in the table below
* - `robots/<model>_duo/`
  - Entry xacro of the Diana Duo (`<model>_duo.urdf.xacro`, `<model>_duo.srdf.xacro`)
* - `robots/common/`
  - xacro macros shared by all models:
    - `diana_arm.xacro`: links, joints, and self-collision capsules of the arm
    - `diana_robot.xacro`: adds the end effector and the Gazebo transmissions to the arm
    - `diana_duo.xacro`: places two arms on the dual-arm mount
    - `diana_arm.srdf.xacro`, `group_definition.xacro`: SRDF planning group, predefined poses, and link pairs with disabled collision checking
    - `utils.xacro`: helper macros for inertia, limits, dynamics, kinematics, and more
* - `accessories/`
  - Accessories of the Diana Duo:
    - `diana_duo_mount/`: xacro, inertia (`inertials.yaml`), and the mounting poses of the two arms (`kinematics.yaml`) of the dual-arm mount
    - `diana_head/`: xacro, inertia, and mounting pose of the head
* - `end_effectors/`
  - Generic end-effector xacro macros (`common/`); this version contains no parameters for a specific end effector
* - `meshes/`
  - 3D models: `robots/<model>/visual/` (`.dae`), `robots/<model>/collision/` (`.stl`), plus `accessories/diana_duo_mount/` and `accessories/diana_head/`
* - `launch/`
  - `visualize_diana.launch.py`
* - `rviz/`
  - `visualize_diana.rviz`
* - `scripts/`
  - Helper scripts that generate URDF files (`create_urdf.sh`, `create_urdf.py`) and start the visualization (`visualize_diana.sh`) inside Docker
* - `test/`
  - `urdf_tests.py`: checks that the URDF of the three single-arm models expands correctly
::::

The build installs `accessories/`, `end_effectors/`, `launch/`, `meshes/`, `robots/`, and `rviz/` to `share/diana_description/`; `scripts/` and `test/` are used only from the source directory.

### Model Parameter Files

| File | Content |
| --- | --- |
| `joint_limits.yaml` | Position (`lower`, `upper`), velocity (`velocity`), and torque (`effort`) limits of each joint, plus the position-based velocity limits (`velocity_offset`, `deceleration_limit`) |
| `kinematics.yaml` | Position (`x`, `y`, `z`) and orientation (`roll`, `pitch`, `yaw`) of each joint relative to the previous frame |
| `dynamics.yaml` | Dynamic parameters of each joint (`D`, `K`, `damping`, `friction`, `mu_coulomb`, `mu_viscous`, `motor_inertia`, `gear_ratio`) |
| `inertials.yaml` | Mass, center of mass, and inertia of each link |
| `collision_capsule.yaml` | Self-collision capsules of each link (position `xyz`, direction `direction`, length `length`, radius `radius`) |
| `accelerometers.yaml` | Accelerometer configuration; currently `none` for all three models, so no accelerometer frames are generated |

### Link and Joint Naming

The links of a single arm are named `<prefix>link0` to `link8`; the joints are `<prefix>joint1` to `joint7` (revolute) and the fixed `joint8`. The prefix is `<arm_prefix>_<robot_type>_`: without `arm_prefix` it is `<robot_type>_`, for example `diana3_joint1`; with `arm_prefix:=left` it is `left_diana7_joint1`; with `no_prefix:=true` there is no prefix. `link0` is attached to the `base` link through the fixed joint `<prefix>base_joint`; with `with_sc:=true` each link also gets a `<link name>_sc` child link.

In the Diana Duo, the links of the dual-arm mount are `diana_duo_mount_mounting_point`, `diana_duo_mount_origin`, and `diana_duo_mount_<arm_prefix>` (default `left` and `right`); the head consists of `head_link` and `head_camera_mounting_point`. Each arm is first attached to `<arm_prefix>_base`; its links and joints follow the rule above, for example `left_diana7_joint1` and `right_diana7_link8`.

## Visualization in RViz

````{only} ros2_jazzy
Visualization only loads the model. It does not connect to the robot and never moves it. First build and source a workspace that contains `diana_description` as described in the Development Setup ([Humble](humble/development.md), [Jazzy](jazzy/development.md)); `diana_description` depends on `xacro`, `rviz2`, and `joint_state_publisher_gui`.
````

````{only} not ros2_jazzy
Visualization only loads the model. It does not connect to the robot and never moves it. First build and source a workspace that contains `diana_description` as described in the [Development Setup](humble/development.md); `diana_description` depends on `xacro`, `rviz2`, and `joint_state_publisher_gui`.
````

```bash
ros2 launch diana_description visualize_diana.launch.py robot_type:=diana3
```

This launch file expands `robots/<robot_type>/<robot_type>.urdf.xacro` with `hand:=false` and `ee_id:=none`, and starts `robot_state_publisher`, `joint_state_publisher_gui`, and RViz (configuration `rviz/visualize_diana.rviz`, fixed frame `base`). Drag the sliders in `joint_state_publisher_gui` to see the corresponding pose in RViz.

| Launch argument | Default | Description |
| --- | --- | --- |
| `robot_type` | `diana3` | Robot model, that is, the directory name under `robots/`: `diana3`, `diana7`, `diana7g2`; a Duo directory name such as `diana7_duo` expands the corresponding Diana Duo entry. Pass it explicitly and keep it consistent with the robot on site |

### How Each Model Looks

The images below show the six models in RViz started with the command above. The `joint_state_publisher_gui` window is used to drag the joints; for the Duo models it lists the `left_` joints first, then the `right_` joints.

```{figure} ../../_static/images/ros2-description-diana3.png
:alt: diana3 in RViz
:width: 100%

`diana3` (`robot_type:=diana3`)
```

```{figure} ../../_static/images/ros2-description-diana7.png
:alt: diana7 in RViz
:width: 100%

`diana7` (`robot_type:=diana7`)
```

```{figure} ../../_static/images/ros2-description-diana7g2.png
:alt: diana7g2 in RViz
:width: 100%

`diana7g2` (`robot_type:=diana7g2`)
```

```{figure} ../../_static/images/ros2-description-diana3_duo.png
:alt: diana3_duo in RViz
:width: 100%

`diana3_duo` (`robot_type:=diana3_duo`)
```

```{figure} ../../_static/images/ros2-description-diana7_duo.png
:alt: diana7_duo in RViz
:width: 100%

`diana7_duo` (`robot_type:=diana7_duo`)
```

```{figure} ../../_static/images/ros2-description-diana7g2_duo.png
:alt: diana7g2_duo in RViz
:width: 100%

`diana7g2_duo` (`robot_type:=diana7g2_duo`)
```

## Generating URDF Files

URDF and SRDF files can also be generated without installing ROS 2: run `scripts/create_urdf.sh` in the `diana_description` source directory. The script first builds a Docker image named `urdf_creation` (based on `osrf/ros:humble-desktop`; Docker must be installed and the image registry reachable), then builds `diana_description` in the container and calls `scripts/create_urdf.py`, passing all arguments through to `create_urdf.py`:

```bash
./scripts/create_urdf.sh diana3 --with-sc
```

| Argument | Meaning |
| --- | --- |
| `robot_model` | Robot model: `diana3`, `diana7`, `diana7g2`, or `all` (all three models); without it, no file is generated |
| `--with-sc` | Adds the self-collision capsules to the URDF (xacro argument `with_sc`) |
| `--no-prefix` | Removes the prefix from link, joint, and visual names (xacro argument `no_prefix`) |
| `--abs-path` | Replaces `package://diana_description` with an absolute path |
| `--host-dir` | Used together with `--abs-path` to set the host directory written into the URDF |
| `--no-ee`, `--robot-ee`, `--only-ee` | End-effector options; `--robot-ee` currently accepts only its default `none`, and this version has no usable end effector |

The generated `<robot_type>.urdf` and `<robot_type>.srdf` are written to the `urdfs/` directory in the `diana_description` source directory. `scripts/visualize_diana.sh` starts the visualization of the previous section in a container in the same way (an X11 display is required) and passes its arguments through to `visualize_diana.launch.py`, for example `./scripts/visualize_diana.sh robot_type:=diana3`.

## xacro Arguments

The entry xacro files can be expanded directly; pass arguments as `name:=value`.

### Single-Arm Entry

Applies to `robots/<model>/<model>.urdf.xacro` (identical for `diana3`, `diana7`, and `diana7g2`):

| Argument | Default | Description |
| --- | --- | --- |
| `robot_type` | The model of the entry file | Model identifier. The arm model is always generated for the model of the entry file; this argument is only used for the child link name of `world_joint` when `gazebo:=true` |
| `arm_prefix` | empty | Prefix of link and joint names; an underscore is appended automatically when non-empty; used to tell several arms apart |
| `no_prefix` | `false` | If `true`, the prefix is removed from link, joint, and visual names |
| `with_sc` | `false` | If `true`, each link gets a `<link name>_sc` child link containing the self-collision capsules defined in `collision_capsule.yaml` (radius enlarged by 0.03 m) |
| `gazebo` | `false` | If `true`, no `base` link is generated; a `world` link and `world_joint` are generated instead, and the joint transmissions required by Gazebo simulation are added |
| `xyz`, `rpy` | `0 0 0` | Position and orientation of `world_joint` when `gazebo:=true` |
| `hand` | `false` | If `true`, the end effector given by `ee_id` is mounted; with `ee_id` set to `diana_hand` no link is added, and any other value requires the parameter files under `end_effectors/<ee_id>/` |
| `ee_id` | empty | End-effector identifier, corresponding to `end_effectors/<ee_id>/` |
| `special_connection`, `xyz_ee`, `rpy_ee`, `tcp_xyz`, `tcp_rpy` | empty, `0 0 0` | Connection frame of the end effector, its pose relative to the flange, and the TCP pose |
| `safety_distance` | `0.03` | Safety distance of the end-effector collision geometry, in meters |
| `description_pkg` | `diana_description` | Name of the description package that holds the meshes |

The arm base `link0` is always attached to the `base` link. For example, expand `diana3` with the self-collision capsules:

```bash
ros2 run xacro xacro \
  $(ros2 pkg prefix diana_description)/share/diana_description/robots/diana3/diana3.urdf.xacro \
  with_sc:=true
```

The matching SRDF entry is `robots/<model>/<model>.srdf.xacro`, with the arguments `robot_type`, `arm_prefix`, `no_prefix`, `hand`, and `ee_id`. It defines the planning group `<prefix>arm` (from `<prefix>link0` to `<prefix>link8`), the predefined poses `ready` and `extended`, a virtual joint from `world` to `base`, and the link pairs that need no collision checking.

### Diana Duo Entry

`robots/<model>_duo/<model>_duo.urdf.xacro` places two arms on one dual-arm mount. The pose of each arm relative to the mount comes from `diana_duo_mount_left` and `diana_duo_mount_right` in `accessories/diana_duo_mount/kinematics.yaml`; the pose of the head comes from `accessories/diana_head/kinematics.yaml`.

| Argument | Default | Description |
| --- | --- | --- |
| `robot_types` | Set by the directory, for example `['diana7','diana7']` for `diana7_duo` | List of the models of the left and right arms |
| `arm_prefixes` | `['left','right']` | List of the name prefixes of the left and right arms |
| `no_prefix` | `false` | If `true`, the prefix is removed from link, joint, and visual names |
| `with_sc` | `false` | If `true`, the self-collision capsules are added; same meaning as in the single-arm entry |
| `base_mount` | `base` | Name of the parent frame that the mount is attached to; if it is `base`, the entry file creates the `base` link itself |
| `hand` | `false` | If `true`, the end effector given by `ee_id` is mounted on both arms |
| `ee_id` | `diana_hand` | End-effector identifier |
| `special_connection`, `xyz_ee`, `rpy_ee`, `tcp_xyz`, `tcp_rpy` | empty, `0 0 0`, `0 0 -π/4`, empty, `0 0 0` | Connection frame of the end effector, its pose relative to the flange, and the TCP pose |
| `safety_distance` | `0.03` | Safety distance of the end-effector collision geometry, in meters |
| `description_pkg` | `diana_description` | Name of the description package that holds the meshes |

The matching SRDF entry is `robots/<model>_duo/<model>_duo.srdf.xacro`, with the arguments `robot_types`, `arm_prefixes`, `hand`, and `ee_id` and the same defaults as above. It defines one planning group per arm (for example `left_diana7_arm` and `right_diana7_arm`) and excludes the link pairs between the mount and the arms, and between the two arms, that need no checking. Use the same `robot_types` and `arm_prefixes` when generating the URDF and the SRDF.

`````{only} ros2_jazzy
```{note}
The Diana Duo entry contains no `ros2_control` configuration and has no `gazebo` argument. In Jazzy, the IP addresses of the arms (`robot_ips`) and the `ros2_control` configuration required for real robots are added by `urdf/diana_duo.urdf.xacro` of [`diana_bringup`](jazzy/packages/diana_bringup.md), and the configuration required for Gazebo simulation is added by [`diana_gazebo_bringup`](jazzy/packages/diana_gazebo_bringup.md). Humble has no xacro that adds a `ros2_control` configuration for the Diana Duo and no matching launch file, so it cannot be used directly for real robots or Gazebo simulation.
```
`````

`````{only} not ros2_jazzy
```{note}
The Diana Duo entry contains no `ros2_control` configuration and has no `gazebo` argument. `diana_ros2` Humble has no xacro that adds a `ros2_control` configuration for the Diana Duo and no matching launch file, so it cannot be used directly for real robots or Gazebo simulation.
```
`````

## Use by Other Packages

````{only} ros2_jazzy
The tables below are split by distribution, because the package structure differs slightly between the two branches.
````

````{only} ros2_jazzy
**Humble**
````

| Package | How it is used |
| --- | --- |
| [`diana_bringup`](humble/packages/diana_bringup.md) | `urdf/diana_arm.urdf.xacro` includes `robots/<robot_type>/<robot_type>.urdf.xacro` and adds `ros2_control/diana_arm.ros2_control.xacro` of `diana_hardware`; `diana.launch.py` expands it as `robot_description`; `example.launch.py` uses `rviz/visualize_diana.rviz` when it starts RViz |
| [`diana_moveit_config`](humble/packages/diana_moveit_config.md) | `moveit.launch.py` expands `urdf/diana_arm.urdf.xacro` of `diana_bringup`, and `move_group.launch.py` expands `robots/<robot_type>/<robot_type>.urdf.xacro` directly; both expand `robots/<robot_type>/<robot_type>.srdf.xacro` as `robot_description_semantic` |
| [`diana_gazebo_bringup`](humble/packages/diana_gazebo_bringup.md) | `urdf/diana_arm.gazebo.xacro` includes the single-arm entry and adds the `ros2_control` and Gazebo plugin configuration; `gazebo_diana_arm_example_controller.launch.py` expands it with `gazebo:=true`; `visualize_diana_robot.launch.py` expands the single-arm entry directly with `gazebo:=true`. Both launch files add the parent directory of `diana_description` to the Gazebo resource search path `GZ_SIM_RESOURCE_PATH` and use `rviz/visualize_diana.rviz` |
| `diana_gazebo_hardware` | Expands `robots/<robot_type>/<robot_type>.urdf.xacro` at runtime with `no_prefix:=true hand:=false gazebo:=false` into an unprefixed single-arm model, used to export the robot model interfaces |
| [`diana_hardware`](humble/packages/diana_hardware.md) | Test dependency only |

````{only} ros2_jazzy
**Jazzy**

| Package | How it is used |
| --- | --- |
| [`diana_bringup`](jazzy/packages/diana_bringup.md) | `urdf/diana.urdf.xacro` includes `robots/<robot_type>/<robot_type>.urdf.xacro` and adds the ros2_control configuration; `urdf/diana_duo.urdf.xacro` includes `robots/<model>_duo/<model>_duo.urdf.xacro` (the directory is taken from the first element of `robot_types`) and adds the ros2_control configuration of each arm; `diana_duo.launch.py` expands the matching `<model>_duo.srdf.xacro` as the semantic description |
| [`diana_moveit_config`](jazzy/packages/diana_moveit_config.md) | `moveit.launch.py` and `move_group.launch.py` expand `robots/<robot_type>/<robot_type>.srdf.xacro` as `robot_description_semantic`; `move_group_duo.launch.py` expands `robots/<model>_duo/<model>_duo.srdf.xacro` (the directory is also taken from the first element of `robot_types`) |
| [`diana_gazebo_bringup`](jazzy/packages/diana_gazebo_bringup.md) | `urdf/diana.gazebo.urdf.xacro` includes the single-arm entry; `urdf/diana_duo.gazebo.urdf.xacro` and `urdf/diana_duo_with_sensors.gazebo.urdf.xacro` include the Diana Duo entry; the launch files add the parent directory of `diana_description` to the Gazebo resource search path `GZ_SIM_RESOURCE_PATH` |
| `diana_gazebo_hardware` | Expands `robots/<robot_type>/<robot_type>.urdf.xacro` at runtime into an unprefixed single-arm model, used to export the robot model interfaces |
| [`diana_selfcollision`](jazzy/packages/diana_selfcollision.md) | Runtime dependency on this package; the URDF and SRDF of the Diana Duo are generated from this package |
````


Your own packages can reference it the same way, for example `$(find diana_description)/robots/diana3/diana3.urdf.xacro` in xacro.
