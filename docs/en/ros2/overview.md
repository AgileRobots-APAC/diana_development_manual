# ROS 2 Overview and Distribution Selection

When choosing a distribution, check Ubuntu, ROS 2, and the package versions in the workspace together. Humble and Jazzy correspond to different branches of `diana_ros2`. The package names and overall structure are largely the same, but the sources, dependencies, and some packages differ; for example, Jazzy supports the dual-arm Diana Duo and includes a self-collision package. <!-- jazzy -->
When choosing a distribution, check Ubuntu, ROS 2, and the package versions in the workspace together. This chapter describes the Humble branch of `diana_ros2`. <!-- no-jazzy -->

Model visualization, MoveIt planning, and fake-hardware demos are not equivalent to validating control on a real robot. Before using the example controllers or MoveIt, also check the network, the controller, the safety interfaces, and the configuration of the selected robot model.

## Based on FCI

The Diana ROS 2 packages are built on top of FCI. The `ros2_control` hardware interface (`diana_hardware` on Humble, `diana_hardware` on Jazzy) reads the robot state and sends commands through FCI at a realtime cycle, and the controllers, MoveIt, and the examples all control the real robot through it. The network, realtime, and safety prerequisites of FCI therefore apply to ROS 2 as well; see the [FCI chapter](../fci/control_modes.md) for control modes and data flow. <!-- jazzy -->
The Diana ROS 2 packages are built on top of FCI. The `ros2_control` hardware interface (`diana_hardware`) reads the robot state and sends commands through FCI at a realtime cycle, and the controllers, MoveIt, and the examples all control the real robot through it. The network, realtime, and safety prerequisites of FCI therefore apply to ROS 2 as well; see the [FCI chapter](../fci/control_modes.md) for control modes and data flow. <!-- no-jazzy -->

## Gripper Is Not Supported

Diana robots come with no matching gripper, and the Diana ROS 2 packages provide no gripper support. You may install a gripper of your own, but these packages contain no driver or control for it. The source still contains gripper-related leftovers inherited from franka_ros2; they are not Diana features and must not be used. The leftovers in each distribution are:

- `diana_gripper` package
  - Humble: Present, version 2.7.0; contains only `CMakeLists.txt`, `package.xml`, and an empty `__init__.py`, is built with the workspace, and has no nodes or launch files
  - Jazzy: Not present <!-- jazzy -->
- Launch argument `load_gripper` of `diana.launch.py` in `diana_bringup` (can only be `false`, the default; `true` is not supported)
  - Humble: Passed as the xacro argument `hand` and as a parameter to `ros2_control_node`
  - Jazzy: Same as Humble <!-- jazzy -->
- `load_gripper` in other launch and configuration files
  - Humble: A field of `diana.config.yaml` (`"false"`), passed on by `example.launch.py` and `joint_impedance_with_ik_example_controller.launch.py`; the launch files of `diana_gazebo_bringup` and `diana_moveit_config` pass it as the xacro argument `hand`
  - Jazzy: A field of `diana.config.yaml` and `diana_duo.config.yaml` (`"false"`); `diana_duo.launch.py` and the launch files of `diana_gazebo_bringup` and `diana_moveit_config` pass it as the xacro argument `hand` <!-- jazzy -->
- `diana_gripper/joint_states` in the `joint_state_publisher` sources
  - Humble: Always included by `diana.launch.py` and by `moveit.launch.py` of `diana_moveit_config`; no node publishes this topic
  - Jazzy: Not included <!-- jazzy -->
- `gripper_example_controller` in `controllers.yaml`
  - Humble: Registered, but its type `diana_example_controllers/GripperExampleController` does not exist, so loading it fails
  - Jazzy: Not present <!-- jazzy -->
- Actions `Grasp`, `Homing`, `Move` and message `GraspEpsilon` in `diana_msgs`
  - Humble: Definitions only; no package provides or uses them
  - Jazzy: Same as Humble <!-- jazzy -->
- Handling of the `<robot_name>_hand_tcp` link in `diana_semantic_components`
  - Humble: If the URDF contains this link, the end-effector and stiffness frames of `DianaRobotState` use it; otherwise they use the link at index 8 of the URDF link list
  - Jazzy: Same as Humble; otherwise `<robot_name>_link8` is used <!-- jazzy -->
- Parameter `load_gripper` of `joint_impedance_with_ik_example_controller`
  - Humble: Can only be `false`
  - Jazzy: Same as Humble; the controller declares the parameter with default `false` <!-- jazzy -->

`load_gripper` can only be `false` (the default); do not load `gripper_example_controller`, and do not use the messages and actions above.

## Distribution Comparison <!-- jazzy -->

| Item | Humble | Jazzy | <!-- jazzy -->
| --- | --- | --- | <!-- jazzy -->
| Platform | Ubuntu 22.04 | Ubuntu 24.04 | <!-- jazzy -->
| Packages | All `diana_*`; also `diana_gripper` (not supported, build skeleton only) | All `diana_*`; also `diana_selfcollision` (self-collision checking, used by Diana Duo) | <!-- jazzy -->
| Dual-arm Diana Duo | No Duo launch or configuration files | Supported, with `diana_duo.launch.py` and `diana_duo.config.yaml` | <!-- jazzy -->
| Robot description [`diana_description`](diana_description.md) (shared by both) | Imported through `dependency.repos` in the source | Imported through `dependency.repos` in the source | <!-- jazzy -->
| Default namespace in `diana.config.yaml` | `NS_1` | Empty | <!-- jazzy -->
| Documentation | [diana_ros2: Humble](humble/index.md) | [diana_ros2: Jazzy](jazzy/index.md) | <!-- jazzy -->

## Shared Prerequisites

For both distributions, real-robot control connects to the robot through libfranka for diana (FCI) and needs the same prerequisites: <!-- jazzy -->
Real-robot control connects to the robot through libfranka for diana (FCI) and needs these prerequisites: <!-- no-jazzy -->

- the teach pendant is in Collaborative mode and FCI is enabled, see the [FCI chapter](../fci/overview.md);
- the control PC can reach the controller, see [Network Setup](../programming/network.md);
- any operation that moves the robot or applies torque requires the on-site checks in [Safety Notes](../reference/safety.md) first.

```{important}
Do not mix Humble and Jazzy package sources, dependency versions, or workspaces. The default address of Diana robots is `192.168.10.75`, which matches the default controller A-port address given in [Network Setup](../programming/network.md). When connecting to a real robot, confirm the address on the teach pendant and pass `robot_ip` explicitly. <!-- jazzy -->
The default address of Diana robots is `192.168.10.75`, which matches the default controller A-port address given in [Network Setup](../programming/network.md). When connecting to a real robot, confirm the address on the teach pendant and pass `robot_ip` explicitly. <!-- no-jazzy -->
```
