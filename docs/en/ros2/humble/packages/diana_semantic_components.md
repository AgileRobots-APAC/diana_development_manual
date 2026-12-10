# `diana_semantic_components`

## Installation

See [Development Setup](../development.md). The source repository is [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git) (branch `humble`); this package lives in its `diana_semantic_components/` directory.

## Package Overview

`diana_semantic_components` is a C++ library (namespace `diana_semantic_components`) that wraps the raw `ros2_control` interfaces exported by [diana_hardware](diana_hardware.md) into typed classes. Controllers use these classes to read the robot state, evaluate the dynamics model, and send Cartesian pose or velocity commands, without handling interface names and element order themselves.

| Class | Header | Wraps |
| --- | --- | --- |
| `DianaSemanticComponentInterface` | `diana_semantic_component_interface.hpp` | base class with loaned state and command interface handling |
| `DianaRobotState` | `diana_robot_state.hpp` | the `robot_state` interface, converted to `diana_msgs/msg/DianaRobotState` |
| `DianaRobotModel` | `diana_robot_model.hpp` | the `robot_model` and `robot_state` interfaces, giving access to the dynamics model |
| `DianaCartesianPoseInterface` | `diana_cartesian_pose_interface.hpp` | the `cartesian_pose_command` / `cartesian_pose_state` (and elbow) interfaces |
| `DianaCartesianVelocityInterface` | `diana_cartesian_velocity_interface.hpp` | the `cartesian_velocity` (and elbow) interfaces |

```{figure} ../../../../_static/images/ros2-humble-semantic-components-en.png
:alt: Relationship between the semantic components, the hardware interfaces and the controllers that use them
:width: 100%

Where the semantic components sit: the interfaces exported by `diana_hardware` on the left, the classes of this package in the middle, and the packages and example controllers that use them on the right.
```

The package (version `2.7.0`) builds the shared library `diana_semantic_components`. The dependencies declared in `package.xml` are `rclcpp`, `diana_msgs`, `sensor_msgs`, `geometry_msgs`, `hardware_interface`, `controller_interface`, `diana_hardware`, `rclcpp_lifecycle`, `urdf`, `eigen` and `libdiana`; `CMakeLists.txt` requires `find_package(Diana 1.0.0 REQUIRED)` and links `Diana::Diana`, and types such as `franka::RobotState` and `franka::Frame` come from the libfranka for diana headers. Headers are installed under `include/diana_semantic_components/`.

```{tip}
Use the semantic components in your controllers instead of listing raw interface names such as `diana3_joint1/position` or `0/cartesian_pose_command`. The classes build the correct names (including the arm prefix), return them in the order they expect, and check sizes and elbow usage for you.
```

## Call Flow

Whichever class you use, the pattern inside a controller is the same: construct the class during initialization or configuration, return the interface names it gives you from the interface-configuration callbacks, hand it the interfaces the controller manager lends you on activation, read and write it in every control cycle, and release the interfaces on deactivation.

```{figure} ../../../../_static/images/ros2-humble-semantic-flow-en.png
:alt: Order in which controller callbacks call the semantic component methods
:width: 80%

The order in which the controller callbacks run (left) and the semantic component methods called in each of them (right).
```

```{note}
`update()` runs in the real-time loop. Do slow work such as constructing the classes and parsing the URDF in `on_configure`, and only read and write interfaces in `update()`.
```

Each class is described below, method by method, with code excerpts showing its actual use in the `diana_ros2` source (branch `humble`).

## DianaSemanticComponentInterface

Base class of the two Cartesian command classes (`DianaCartesianPoseInterface`, `DianaCartesianVelocityInterface`). It is a copy of the `ros2_control` semantic component interface extended with access to command interfaces.

| Method | Description |
| --- | --- |
| `DianaSemanticComponentInterface(const std::string& name, size_t state_interface_size = 0, size_t command_interface_size = 0)` | constructor; `name` is the default prefix of generated interface names |
| `std::vector<std::string> get_state_interface_names()` | state interface names to return from `state_interface_configuration()`; if the name list is empty, `<name>/1`, `<name>/2`, ... are generated |
| `std::vector<std::string> get_command_interface_names()` | command interface names to return from `command_interface_configuration()`; if the name list is empty, `<name>/1`, `<name>/2`, ... are generated |
| `bool assign_loaned_state_interfaces(std::vector<hardware_interface::LoanedStateInterface>&)` | call in `on_activate`; picks the matching loaned interfaces in the order of `get_state_interface_names()`, returns false if any is missing |
| `bool assign_loaned_command_interfaces(std::vector<hardware_interface::LoanedCommandInterface>&)` | call in `on_activate` |
| `void release_interfaces()` | call in `on_deactivate` |
| `std::vector<double> get_values_state_interfaces() const` | current values of all assigned state interfaces |
| `std::vector<double> get_values_command_interfaces() const` | current values of all assigned command interfaces |
| `bool set_values(const std::vector<double>&)` | write all command interfaces; returns false if the size does not match |

## DianaRobotState

Derives from `semantic_components::SemanticComponentInterface<diana_msgs::msg::DianaRobotState>`. It claims one interface, `<robot_name>/robot_state`, and fills a [`DianaRobotState`](diana_msgs.md) message from it.

| Method | Description |
| --- | --- |
| `DianaRobotState(const std::string& name, const std::string& robot_description)` | `name` is the full interface name, for example `diana3/robot_state`; the robot name is taken from the part before the first `/`, or from the robot name in the URDF if `name` is empty. Parses the URDF and throws `std::runtime_error` if parsing fails |
| `void initialize_robot_state_msg(diana_msgs::msg::DianaRobotState& message)` | sets the joint names and array sizes from the revolute joints of the URDF and the `frame_id` fields from the URDF links; call it once on each message object before filling it for the first time |
| `bool get_values_as_message(diana_msgs::msg::DianaRobotState& message)` | converts the current robot state into `message`; returns false (and logs an error) if the interface was not assigned |

The `frame_id` of the base frame is the root link of the URDF; the flange and load frames are the link at index 8 of the URDF link list (traversed through the link tree starting from the root link), and the end-effector and stiffness frames use the same link by default. If the URDF contains a `<robot_name>_hand_tcp` link, the end-effector and stiffness frames use that link instead; this only applies to a robot description with a gripper, which Diana does not support; see [Gripper Is Not Supported](../../overview.md).

This class is what [diana_robot_state_broadcaster](diana_robot_state_broadcaster.md) uses; the excerpt below is taken from its source:

```cpp
// from diana_robot_state_broadcaster/src/diana_robot_state_broadcaster.cpp
// on_configure()
if (!diana_robot_state_) {
  std::string full_prefix = params.arm_prefix.empty() ? "" : params.arm_prefix + "_";
  std::string hw_interface_name = full_prefix + params.robot_type + "/" + state_interface_name;
  diana_robot_state_ = std::make_unique<diana_semantic_components::DianaRobotState>(
      diana_semantic_components::DianaRobotState(hw_interface_name, robot_description));
}
// ...
for (int i = 0; i < 3; ++i) {
  auto& msg = state_buffer_.get_free_buffer();
  diana_robot_state_->initialize_robot_state_msg(msg);
  state_buffer_.commit_free_buffer();
  bool consumed = false;
  state_buffer_.get_active_buffer(consumed);
}

// state_interface_configuration()
state_interfaces_config.names = diana_robot_state_->get_state_interface_names();

// on_activate()
diana_robot_state_->assign_loaned_state_interfaces(state_interfaces_);

// update()
auto& free_state = state_buffer_.get_free_buffer();
free_state.header.stamp = time;

if (!diana_robot_state_->get_values_as_message(free_state)) {
  RCLCPP_ERROR(get_node()->get_logger(), "Failed to get diana state via diana state interface.");
  return controller_interface::return_type::ERROR;
}

// on_deactivate()
diana_robot_state_->release_interfaces();
```

## DianaRobotModel

Derives from `semantic_components::SemanticComponentInterface<diana_hardware::Model>`. It claims two interfaces and exposes the dynamics model of the connected robot.

| Method | Description |
| --- | --- |
| `DianaRobotModel(const std::string& diana_model_interface_name, const std::string& diana_state_interface_name)` | the full names, for example `diana3/robot_model` and `diana3/robot_state`; the default constructor is deleted |
| `std::array<double, 49> getMassMatrix()` | 7x7 mass matrix, column-major, kg m^2 |
| `std::array<double, 7> getCoriolisForceVector()` | Coriolis force vector, Nm |
| `std::array<double, 7> getGravityForceVector()` | gravity vector, Nm |
| `std::array<double, 16> getPoseMatrix(const franka::Frame& frame)` | 4x4 pose of a frame in the base frame, column-major |
| `std::array<double, 42> getBodyJacobian(const franka::Frame& frame)` | 6x7 body Jacobian relative to the given frame, column-major |
| `std::array<double, 42> getZeroJacobian(const franka::Frame& frame)` | 6x7 Jacobian relative to the base frame, column-major |

The pointers behind the two interfaces are resolved on the first call. If the interfaces were not assigned, the methods throw `std::runtime_error`. The excerpt below is taken from `model_example_controller`:

```cpp
// from diana_example_controllers/src/model_example_controller.cpp
// on_configure()
diana_robot_model_ = std::make_unique<diana_semantic_components::DianaRobotModel>(
    diana_semantic_components::DianaRobotModel(
        arm_prefix_ + robot_type_ + "/" + k_robot_model_interface_name,
        arm_prefix_ + robot_type_ + "/" + k_robot_state_interface_name));

// state_interface_configuration()
for (const auto& diana_robot_model_name : diana_robot_model_->get_state_interface_names()) {
  state_interfaces_config.names.push_back(diana_robot_model_name);
}

// on_activate()
diana_robot_model_->assign_loaned_state_interfaces(state_interfaces_);

// update()
std::array<double, 49> mass = diana_robot_model_->getMassMatrix();
std::array<double, 7> coriolis = diana_robot_model_->getCoriolisForceVector();
std::array<double, 7> gravity = diana_robot_model_->getGravityForceVector();
std::array<double, 16> pose = diana_robot_model_->getPoseMatrix(franka::Frame::kJoint4);
std::array<double, 42> joint4_body_jacobian_wrt_joint4 =
    diana_robot_model_->getBodyJacobian(franka::Frame::kJoint4);
std::array<double, 42> endeffector_jacobian_wrt_base =
    diana_robot_model_->getZeroJacobian(franka::Frame::kEndEffector);

// on_deactivate()
diana_robot_model_->release_interfaces();
```

## DianaCartesianPoseInterface

Commands and reads the Cartesian end-effector pose. It claims 16 `cartesian_pose_command` command interfaces and 16 `cartesian_pose_state` state interfaces (`<arm_prefix>0` ... `<arm_prefix>15`). With `command_elbow_active = true` it additionally claims the two `elbow_command` command interfaces and the two `elbow_state` state interfaces (`joint_3_position`, `joint_4_sign`).

| Method | Description |
| --- | --- |
| `DianaCartesianPoseInterface(bool command_elbow_active)` and `DianaCartesianPoseInterface(const std::string& arm_prefix, bool command_elbow_active)` | constructors; `arm_prefix` is prepended to the interface names as is (the example controllers pass it with a trailing underscore, for example `left_`); the one-argument version is the same as an empty `arm_prefix` |
| `bool setCommand(const std::array<double, 16>& pose_command)` | column-major 4x4 pose; returns false if the elbow is active |
| `bool setCommand(const std::array<double, 16>& pose_command, const std::array<double, 2>& elbow)` | pose and elbow `[joint_3_position, joint_4_sign]`; returns false if the elbow is not active |
| `bool setCommand(const Eigen::Quaterniond& quaternion, const Eigen::Vector3d& translation)` | orientation and position; elbow must not be active |
| `bool setCommand(const Eigen::Quaterniond&, const Eigen::Vector3d&, const std::array<double, 2>& elbow_command)` | as above with elbow; elbow must be active |
| `std::array<double, 16> getCommandedPoseMatrix()` | last commanded pose |
| `std::array<double, 16> getCurrentPoseMatrix()` | current pose from the `cartesian_pose_state` interfaces |
| `std::tuple<Eigen::Quaterniond, Eigen::Vector3d> getCurrentOrientationAndTranslation()` | current pose as quaternion and translation |
| `std::tuple<Eigen::Quaterniond, Eigen::Vector3d> getCommandedOrientationAndTranslation()` | commanded pose as quaternion and translation |
| `std::array<double, 2> getCommandedElbowConfiguration()` / `getCurrentElbowConfiguration()` | elbow values; throw `std::runtime_error` if the elbow is not active |
| `static std::vector<double> createColumnMajorTransformationMatrix(const Eigen::Quaterniond&, const Eigen::Vector3d&)` | helper that builds a column-major matrix |

The excerpt below is taken from `cartesian_elbow_example_controller` (elbow active):

```cpp
// from diana_example_controllers/src/cartesian_elbow_example_controller.cpp
// in the header: const bool k_elbow_activated_{true};
// on_configure()
diana_cartesian_pose_ = std::make_unique<diana_semantic_components::DianaCartesianPoseInterface>(
    diana_semantic_components::DianaCartesianPoseInterface(arm_prefix_, k_elbow_activated_));

// command_interface_configuration()
config.names = diana_cartesian_pose_->get_command_interface_names();

// state_interface_configuration()
config.names = diana_cartesian_pose_->get_state_interface_names();
// add the robot time interface
config.names.push_back(arm_prefix_ + robot_type_ + "/robot_time");

// on_activate()
diana_cartesian_pose_->assign_loaned_command_interfaces(command_interfaces_);
diana_cartesian_pose_->assign_loaned_state_interfaces(state_interfaces_);

// update()
if (initialization_flag_) {
  // Get initial elbow configuration values
  initial_elbow_configuration_ = diana_cartesian_pose_->getCurrentElbowConfiguration();
  // Get the initial pose
  initial_pose_configuration_ = diana_cartesian_pose_->getCurrentPoseMatrix();
  // ...
}
// ...
double angle = M_PI / 15.0 * (1.0 - std::cos(M_PI / 5.0 * elapsed_time_));
std::array<double, 16> pose_command = initial_pose_configuration_;
std::array<double, 2> elbow_command = {
    {initial_elbow_configuration_[0] + angle, initial_elbow_configuration_[1]}};

if (diana_cartesian_pose_->setCommand(pose_command, elbow_command)) {
  return controller_interface::return_type::OK;
} else {
  RCLCPP_FATAL(get_node()->get_logger(),
               "Set command failed. Did you activate the elbow command interface?");
  return controller_interface::return_type::ERROR;
}

// on_deactivate()
diana_cartesian_pose_->release_interfaces();
```

```{warning}
Commanding a Cartesian pose moves the robot. Command small, continuous changes from the current pose, with the workspace clear and the emergency stop within reach; see [Safety Boundaries](../../../reference/safety.md).
```

## DianaCartesianVelocityInterface

Commands the Cartesian end-effector velocity. It claims the six `cartesian_velocity` command interfaces (`<arm_prefix>vx`, `vy`, `vz`, `wx`, `wy`, `wz`), and with `command_elbow_active = true` also the two `elbow_command` interfaces and the two `elbow_state` state interfaces. The enum `VX, VY, VZ, WX, WY, WZ` names the element order.

| Method | Description |
| --- | --- |
| `DianaCartesianVelocityInterface(bool command_elbow_active)` and `DianaCartesianVelocityInterface(const std::string& arm_prefix, bool command_elbow_active)` | constructors, same arguments as the pose interface |
| `bool setCommand(const Eigen::Vector3d& linear_velocity_command, const Eigen::Vector3d& angular_velocity_command)` | linear (m/s) and angular (rad/s) velocity in the base frame; elbow must not be active |
| `bool setCommand(const Eigen::Vector3d&, const Eigen::Vector3d&, const std::array<double, 2>& elbow_command)` | same with elbow; elbow must be active |
| `std::array<double, 2> getCommandedElbowConfiguration()` | commanded elbow; throws `std::runtime_error` if the elbow is not active |
| `std::array<double, 2> getCurrentElbowConfiguration()` | current elbow; throws `std::runtime_error` if the elbow is not active |

The excerpt below is taken from `cartesian_velocity_example_controller` (elbow not active):

```cpp
// from diana_example_controllers/src/cartesian_velocity_example_controller.cpp
// in the header: const bool k_elbow_activated_{false};
// on_configure()
diana_cartesian_velocity_ =
    std::make_unique<diana_semantic_components::DianaCartesianVelocityInterface>(
        diana_semantic_components::DianaCartesianVelocityInterface(arm_prefix_,
                                                                   k_elbow_activated_));

// command_interface_configuration()
config.names = diana_cartesian_velocity_->get_command_interface_names();

// on_activate()
diana_cartesian_velocity_->assign_loaned_command_interfaces(command_interfaces_);

// update()
double v_x = std::cos(k_angle_) * v;
double v_z = -std::sin(k_angle_) * v;

Eigen::Vector3d cartesian_linear_velocity(v_x, 0.0, v_z);
Eigen::Vector3d cartesian_angular_velocity(0.0, 0.0, 0.0);

if (diana_cartesian_velocity_->setCommand(cartesian_linear_velocity,
                                          cartesian_angular_velocity)) {
  return controller_interface::return_type::OK;
} else {
  RCLCPP_FATAL(get_node()->get_logger(),
               "Set command failed. Did you activate the elbow command interface?");
  return controller_interface::return_type::ERROR;
}

// on_deactivate()
diana_cartesian_velocity_->release_interfaces();
```

## Translation Utilities

`translation_utils.hpp` (namespace `diana_semantic_components::translation`) holds the conversion helpers used by `DianaRobotState`: `errorsToMessage`, `toWrench`, `toTwist`, `toAccel`, `toPose`, `toInertia`, `toCollisionIndicators`, `toElbow` and `updateTimeStamps`. It is located in the `src/` directory and is an internal implementation detail, not part of the installed headers.

```{note}
The code excerpts on this page are taken from `diana_ros2`, whose source follows the structure of franka_ros2 and carries the Franka Robotics GmbH copyright notice (Copyright (c) 2023 Franka Robotics GmbH, Apache License 2.0); the adapted parts are Copyright (c) 2026 Agile Robots SE. See "License and Third-Party Notices" in the [Manual Overview](/about/overview.md).
```
