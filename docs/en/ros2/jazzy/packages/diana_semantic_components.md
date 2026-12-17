# Semantic Components

Package name: `diana_semantic_components`

## Installation

See [Development Setup](../development.md). The source repository is [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git) (branch `jazzy`); this package is in its `diana_semantic_components/` directory.

## Package Overview

`diana_semantic_components` is a C++ library (namespace `diana_semantic_components`) that wraps the raw `ros2_control` interfaces exported by [diana_hardware](diana_hardware.md) into typed classes. Controllers use these classes to read the robot state, evaluate the dynamics model, and send Cartesian pose or velocity commands, without handling interface names and element order themselves.

| Class | Header | Wraps |
| --- | --- | --- |
| `DianaSemanticComponentInterface` | `diana_semantic_component_interface.hpp` | base class with loaned state and command interface handling |
| `DianaRobotState` | `diana_robot_state.hpp` | the `robot_state` interface, converted to `diana_msgs/msg/DianaRobotState` |
| `DianaRobotModel` | `diana_robot_model.hpp` | the `robot_model` and `robot_state` interfaces, giving access to the dynamics model |
| `DianaCartesianPoseInterface` | `diana_cartesian_pose_interface.hpp` | the `cartesian_pose_command` / `cartesian_pose_state` (and elbow) interfaces |
| `DianaCartesianVelocityInterface` | `diana_cartesian_velocity_interface.hpp` | the `cartesian_velocity` (and elbow) interfaces |

The package depends on `diana_hardware`, `diana_msgs`, `controller_interface`, `hardware_interface`, `realtime_tools`, `rclcpp`, `rclcpp_lifecycle`, `urdf`, `eigen`, `geometry_msgs`, `sensor_msgs`, `std_msgs`, `builtin_interfaces` and `libdiana` (libfranka for diana; `find_package(Diana 1.0.0)` in CMake); types such as `franka::Frame` and `franka::RobotState` come from the libfranka for diana headers. The library is built as the shared library `diana_semantic_components`, and its headers are installed under `include/diana_semantic_components/`.

```{tip}
Use the semantic components in your controllers instead of listing raw interface names such as `0/cartesian_pose_command`. The classes build the correct names (including `arm_prefix`), return them in the order they expect, and check sizes and elbow usage for you.
```

## DianaSemanticComponentInterface

Base class of the Cartesian pose and velocity interfaces; it holds the loaned state and command interfaces. `DianaCartesianPoseInterface` and `DianaCartesianVelocityInterface` fill in their own interface names in their constructors, so the default `name/1`, `name/2`, ... naming in the table below is not used by them.

| Method | Description |
| --- | --- |
| `DianaSemanticComponentInterface(const std::string& name, size_t state_interface_size = 0, size_t command_interface_size = 0)` | Constructor; `name` prefixes the default interface names, the two sizes reserve capacity |
| `bool assign_loaned_state_interfaces(std::vector<hardware_interface::LoanedStateInterface>& state_interfaces)` | On controller activation, obtains the loaned state interfaces in the order of the declared names |
| `bool assign_loaned_command_interfaces(std::vector<hardware_interface::LoanedCommandInterface>& command_interfaces)` | Same for the command interfaces |
| `void release_interfaces()` | Releases the loaned interfaces |
| `virtual std::vector<std::string> get_state_interface_names()` | For the controller's `state_interface_configuration()`; the default generates `name/1`, `name/2`, ... |
| `virtual std::vector<std::string> get_command_interface_names()` | For the controller's `command_interface_configuration()`; the default does the same |
| `std::vector<double> get_values_state_interfaces() const` | Returns the values of all state interfaces |
| `std::vector<double> get_values_command_interfaces() const` | Returns the values of all command interfaces |
| `bool set_values(const std::vector<double>& commanded_values)` | Sets all command interfaces; returns false if the count does not match the number of loaned command interfaces or if writing any interface fails |

## DianaRobotState

Reads the `robot_state` interface and fills a `diana_msgs/msg/DianaRobotState` message. The constructor needs the robot description (URDF), which determines the joint names and the frame names in the message: the part of `name` before `/` is used as the robot name (the robot name from the URDF when `name` is empty), the joints are `<robot_name>_joint1` to `<robot_name>_joint7`, the base frame is `<robot_name>_link0`, and the flange as well as the end-effector and stiffness frames are `<robot_name>_link8`. If the URDF contains a `<robot_name>_hand_tcp` link, the end-effector and stiffness frames use that link instead; this only applies to a robot description with a gripper, which Diana does not support; see [Gripper Is Not Supported](../../overview.md).

| Method | Description |
| --- | --- |
| `DianaRobotState(const std::string& name, const std::string& robot_description)` | `name` is the state interface name, of the form `<arm_prefix>_<robot_type>/robot_state`; throws `std::runtime_error` if the URDF cannot be parsed or lacks the joints and links above |
| `bool assign_loaned_state_interfaces(std::vector<hardware_interface::LoanedStateInterface>& state_interfaces)` | Obtains the loaned interface and resolves the state buffer exported by the hardware; returns true on success |
| `void release_interfaces()` | Drops the cached state buffer pointer and releases the loaned interfaces |
| `virtual void initialize_robot_state_msg(diana_msgs::msg::DianaRobotState& message)` | Initializes the message with the frame names from the URDF |
| `virtual bool get_values_as_message(diana_msgs::msg::DianaRobotState& message)` | Fills the message with the current state (waits until the hardware releases the state buffer); returns false if the state buffer cannot be resolved |

It derives from `semantic_components::SemanticComponentInterface`, so `get_state_interface_names()` returns the claimed interface name.

The snippet below is taken from `src/diana_robot_state_broadcaster.cpp` of [diana_robot_state_broadcaster](diana_robot_state_broadcaster.md), which uses this class:

```cpp
// on_configure()
std::string full_prefix = params_.arm_prefix.empty() ? "" : params_.arm_prefix + "_";
std::string hw_interface_name = full_prefix + params_.robot_type + "/" + state_interface_name_;
diana_robot_state_ = std::make_unique<diana_semantic_components::DianaRobotState>(
    hw_interface_name, robot_description);

// state_interface_configuration()
state_interfaces_config.names = diana_robot_state_->get_state_interface_names();

// on_activate()
if (!diana_robot_state_->assign_loaned_state_interfaces(state_interfaces_)) {
  // ... log an error
  return CallbackReturn::ERROR;
}

// update()
auto& free_state = state_buffer_.get_free_buffer();
free_state.header.stamp = time;
if (!diana_robot_state_->get_values_as_message(free_state)) {
  // ... log an error
  return controller_interface::return_type::ERROR;
}

// on_deactivate()
diana_robot_state_->release_interfaces();
```

Here `state_interface_name_` is `"robot_state"`; with an empty `arm_prefix` the interface name is `<robot_type>/robot_state`. The messages in the buffer are initialized with `initialize_robot_state_msg()` during configuration.

## DianaRobotModel

Gives access to the dynamics model held by the hardware plugin (`diana_hardware::Model`) through the `robot_model` and `robot_state` interfaces. All methods work on a cached robot state: the first read waits for a real state from the hardware, after that the cache is refreshed only once it is older than 1 ms, and if the hardware holds the state buffer at that moment the previous cache is kept. The two interfaces are looked up on the first call; if they are not found, `std::runtime_error` is thrown.

| Method | Description |
| --- | --- |
| `DianaRobotModel(const std::string& diana_model_interface_name, const std::string& diana_state_interface_name)` | The two arguments are the full names of the `robot_model` and `robot_state` interfaces |
| `std::array<double, 49> getMassMatrix()` | 7x7 mass matrix, column-major, in kg·m² |
| `std::array<double, 7> getCoriolisForceVector()` | Coriolis force vector `c = C * dq`, in Nm |
| `std::array<double, 7> getGravityForceVector()` | Gravity vector, in Nm |
| `std::array<double, 16> getPoseMatrix(const franka::Frame& frame)` | 4x4 pose matrix of the given frame in the base frame, column-major |
| `std::array<double, 42> getBodyJacobian(const franka::Frame& frame)` | 6x7 body Jacobian expressed in the given frame, column-major |
| `std::array<double, 42> getZeroJacobian(const franka::Frame& frame)` | 6x7 Jacobian expressed in the base frame, column-major |

The upper three rows of a Jacobian are the linear components, the lower three the angular components.

The snippet below is taken from `src/diana/model_example_controller.cpp` of [diana_example_controllers](diana_example_controllers.md):

```cpp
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

Here `k_robot_model_interface_name` and `k_robot_state_interface_name` are `"robot_model"` and `"robot_state"`, and a non-empty `arm_prefix_` already carries the trailing underscore (`arm_prefix + "_"`).

## DianaCartesianPoseInterface

Sends and reads the Cartesian end-effector pose. It claims 16 `cartesian_pose_command` command interfaces and 16 `cartesian_pose_state` state interfaces, named `<arm_prefix><i>/cartesian_pose_command` and `<arm_prefix><i>/cartesian_pose_state` (`i` from 0 to 15). With `command_elbow_active = true` it also claims two `elbow_command` command interfaces (`<arm_prefix>joint_3_position/elbow_command`, `<arm_prefix>joint_4_sign/elbow_command`) and two `elbow_state` state interfaces (`<arm_prefix>joint_3_position/elbow_state`, `<arm_prefix>joint_4_sign/elbow_state`). Here `arm_prefix` is concatenated as given; no underscore is added.

| Method | Description |
| --- | --- |
| `DianaCartesianPoseInterface(bool command_elbow_active)` and `DianaCartesianPoseInterface(const std::string& arm_prefix, bool command_elbow_active)` | Constructors; `arm_prefix` prefixes the interface names |
| `bool setCommand(const Eigen::Quaterniond& quaternion, const Eigen::Vector3d& translation)` | Pose as quaternion plus translation; returns false when the elbow is active |
| `bool setCommand(const Eigen::Quaterniond& quaternion, const Eigen::Vector3d& translation, const std::array<double, 2>& elbow_command)` | Same with the elbow; returns false when the elbow is not active |
| `bool setCommand(const std::array<double, 16>& pose_command)` | Column-major 4x4 pose; returns false when the elbow is active |
| `bool setCommand(const std::array<double, 16>& pose_command, const std::array<double, 2>& elbow)` | Pose plus elbow `[joint_3_position, joint_4_sign]`; returns false when the elbow is not active |
| `std::array<double, 16> getCommandedPoseMatrix()` | The last commanded pose |
| `std::array<double, 16> getCurrentPoseMatrix()` | The current pose from the `cartesian_pose_state` interfaces |
| `std::tuple<Eigen::Quaterniond, Eigen::Vector3d> getCurrentOrientationAndTranslation()` | The current pose as quaternion and translation |
| `std::tuple<Eigen::Quaterniond, Eigen::Vector3d> getCommandedOrientationAndTranslation()` | The commanded pose as quaternion and translation |
| `std::array<double, 2> getCommandedElbowConfiguration()` / `getCurrentElbowConfiguration()` | Elbow values; throw `std::runtime_error` when the elbow is not active |
| `static std::vector<double> createColumnMajorTransformationMatrix(const Eigen::Quaterniond& quaternion, const Eigen::Vector3d& translation)` | Builds a column-major 4x4 transformation matrix from a quaternion and a translation |

The snippet below is taken from `src/diana/cartesian_elbow_example_controller.cpp` (`k_elbow_activated_` is `true`, and a non-empty `arm_prefix_` carries the trailing underscore):

```cpp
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

// update(): record the initial elbow and pose in the first cycle, then hold the pose and change only joint 3 of the elbow
if (initialization_flag_) {
  initial_elbow_configuration_ = diana_cartesian_pose_->getCurrentElbowConfiguration();
  initial_pose_configuration_ = diana_cartesian_pose_->getCurrentPoseMatrix();
  // ...
}
double angle = M_PI / 15.0 * (1.0 - std::cos(M_PI / 5.0 * elapsed_time_));
std::array<double, 16> pose_command = initial_pose_configuration_;
std::array<double, 2> elbow_command = {
    {initial_elbow_configuration_[0] + angle, initial_elbow_configuration_[1]}};
if (diana_cartesian_pose_->setCommand(pose_command, elbow_command)) {
  return controller_interface::return_type::OK;
} else {
  // ...
  return controller_interface::return_type::ERROR;
}
```

```{warning}
Sending a Cartesian pose moves the robot. Command small, continuous changes relative to the current pose, keep the workspace clear of people and obstacles, and keep the emergency stop within reach; see [Safety Boundaries](../../../reference/safety.md).
```

## DianaCartesianVelocityInterface

Sends the Cartesian end-effector velocity. It claims six `cartesian_velocity` command interfaces named `<arm_prefix><axis>/cartesian_velocity`, with `<axis>` being `vx`, `vy`, `vz`, `wx`, `wy`, `wz` in that order. With `command_elbow_active = true` it also claims two `elbow_command` command interfaces and two `elbow_state` state interfaces (named as above); without the elbow it claims no state interfaces. The enum `VX, VY, VZ, WX, WY, WZ` gives the element order.

| Method | Description |
| --- | --- |
| `DianaCartesianVelocityInterface(bool command_elbow_active)` and `DianaCartesianVelocityInterface(const std::string& arm_prefix, bool command_elbow_active)` | Constructors, same meaning of the arguments as for the pose interface |
| `bool setCommand(const Eigen::Vector3d& linear_velocity_command, const Eigen::Vector3d& angular_velocity_command)` | Linear and angular velocity; returns false when the elbow is active |
| `bool setCommand(const Eigen::Vector3d&, const Eigen::Vector3d&, const std::array<double, 2>& elbow_command)` | Same with the elbow; returns false when the elbow is not active |
| `std::array<double, 2> getCommandedElbowConfiguration()` | Commanded elbow values; throws `std::runtime_error` when the elbow is not active |
| `std::array<double, 2> getCurrentElbowConfiguration()` | Current elbow values; throws `std::runtime_error` when the elbow is not active |

The snippet below is taken from `src/diana/cartesian_velocity_example_controller.cpp` (`k_elbow_activated_` is `false`):

```cpp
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
Eigen::Vector3d cartesian_linear_velocity(v_x, 0.0, v_z);
Eigen::Vector3d cartesian_angular_velocity(0.0, 0.0, 0.0);

if (diana_cartesian_velocity_->setCommand(cartesian_linear_velocity,
                                           cartesian_angular_velocity)) {
  return controller_interface::return_type::OK;
} else {
  // ...
  return controller_interface::return_type::ERROR;
}

// on_deactivate()
diana_cartesian_velocity_->release_interfaces();
```

```{warning}
Sending a Cartesian velocity moves the robot. Start with very small velocities, keep the workspace clear of people and obstacles, and keep the emergency stop within reach; see [Safety Boundaries](../../../reference/safety.md).
```

```{note}
The code snippets on this page are adapted from `franka_ros2`, whose source carries the Franka Robotics GmbH copyright notice (Copyright (c) 2023 Franka Robotics GmbH, Apache License 2.0). See "License and Third-Party Notices" in the [Manual Overview](/about/overview.md).
```
