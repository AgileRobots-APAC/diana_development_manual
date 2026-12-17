# 语义组件

软件包名称：`diana_semantic_components`

## 安装

请参阅 [开发准备](../development.md)。源码仓库为 [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git)（分支 `jazzy`），本包位于其中的 `diana_semantic_components/` 目录。

## 软件包概述

`diana_semantic_components` 是一个 C++ 库（命名空间 `diana_semantic_components`），把 [diana_hardware](diana_hardware.md) 导出的原始 `ros2_control` 接口封装为带类型的类。控制器使用这些类读取机器人状态、计算动力学模型、下发笛卡尔位姿或速度命令，而不必自己处理接口名和元素顺序。

| 类 | 头文件 | 封装对象 |
| --- | --- | --- |
| `DianaSemanticComponentInterface` | `diana_semantic_component_interface.hpp` | 基类，负责借出的状态与命令接口 |
| `DianaRobotState` | `diana_robot_state.hpp` | `robot_state` 接口，转换为 `diana_msgs/msg/DianaRobotState` |
| `DianaRobotModel` | `diana_robot_model.hpp` | `robot_model` 与 `robot_state` 接口，用于访问动力学模型 |
| `DianaCartesianPoseInterface` | `diana_cartesian_pose_interface.hpp` | `cartesian_pose_command` / `cartesian_pose_state`（及肘部）接口 |
| `DianaCartesianVelocityInterface` | `diana_cartesian_velocity_interface.hpp` | `cartesian_velocity`（及肘部）接口 |

本包依赖 `diana_hardware`、`diana_msgs`、`controller_interface`、`hardware_interface`、`realtime_tools`、`rclcpp`、`rclcpp_lifecycle`、`urdf`、`eigen`、`geometry_msgs`、`sensor_msgs`、`std_msgs`、`builtin_interfaces` 和 `libdiana`（libfranka for diana；CMake 中为 `find_package(Diana 1.0.0)`）；`franka::Frame`、`franka::RobotState` 等类型来自 libfranka for diana 的头文件。库编译为共享库 `diana_semantic_components`，头文件安装在 `include/diana_semantic_components/` 下。

```{tip}
请在控制器中使用这些语义组件，而不是自己列出 `0/cartesian_pose_command` 之类的原始接口名。这些类会拼出正确的接口名（含 `arm_prefix`），按其预期顺序返回，并检查大小和肘部的使用。
```

## DianaSemanticComponentInterface

笛卡尔位姿和速度接口的基类，持有借出的状态接口和命令接口。`DianaCartesianPoseInterface` 和 `DianaCartesianVelocityInterface` 在构造时就填好了自己的接口名，因此不会用到下表中默认的 `name/1`、`name/2` ... 命名。

| 方法 | 说明 |
| --- | --- |
| `DianaSemanticComponentInterface(const std::string& name, size_t state_interface_size = 0, size_t command_interface_size = 0)` | 构造函数；`name` 为默认接口名的前缀，两个大小用于预留容量 |
| `bool assign_loaned_state_interfaces(std::vector<hardware_interface::LoanedStateInterface>& state_interfaces)` | 在控制器激活时，按已声明的接口名顺序取得借出的状态接口 |
| `bool assign_loaned_command_interfaces(std::vector<hardware_interface::LoanedCommandInterface>& command_interfaces)` | 同上，针对命令接口 |
| `void release_interfaces()` | 释放借出的接口 |
| `virtual std::vector<std::string> get_state_interface_names()` | 用于控制器的 `state_interface_configuration()`；默认实现生成 `name/1`、`name/2` ... |
| `virtual std::vector<std::string> get_command_interface_names()` | 用于控制器的 `command_interface_configuration()`；默认实现同上 |
| `std::vector<double> get_values_state_interfaces() const` | 返回所有状态接口的值 |
| `std::vector<double> get_values_command_interfaces() const` | 返回所有命令接口的值 |
| `bool set_values(const std::vector<double>& commanded_values)` | 设置所有命令接口的值；数量与借出的命令接口数不一致或任一接口写入失败时返回 false |

## DianaRobotState

读取 `robot_state` 接口，并填充 `diana_msgs/msg/DianaRobotState` 消息。构造时需要机器人描述（URDF），它用于确定关节名称和消息中的坐标系名称：`name` 中 `/` 之前的部分作为机器人名称（`name` 为空时取 URDF 中的机器人名），关节为 `<机器人名称>_joint1` 到 `<机器人名称>_joint7`，基坐标系为 `<机器人名称>_link0`，法兰以及末端和刚度坐标系均为 `<机器人名称>_link8`。URDF 中存在 `<机器人名称>_hand_tcp` 连杆时，末端和刚度坐标系改用该连杆；这只适用于带夹爪的机器人描述，Diana 不支持夹爪，见[夹爪不受支持](../../overview.md)。

| 方法 | 说明 |
| --- | --- |
| `DianaRobotState(const std::string& name, const std::string& robot_description)` | `name` 为状态接口名，形如 `<arm_prefix>_<robot_type>/robot_state`；URDF 无法解析或缺少上述关节、连杆时抛出 `std::runtime_error` |
| `bool assign_loaned_state_interfaces(std::vector<hardware_interface::LoanedStateInterface>& state_interfaces)` | 取得借出的接口并解析硬件导出的状态缓冲；成功返回 true |
| `void release_interfaces()` | 清除缓存的状态缓冲指针并释放借出的接口 |
| `virtual void initialize_robot_state_msg(diana_msgs::msg::DianaRobotState& message)` | 用 URDF 中的坐标系名称初始化消息 |
| `virtual bool get_values_as_message(diana_msgs::msg::DianaRobotState& message)` | 用当前状态填充消息（会等待硬件释放状态缓冲）；无法解析状态缓冲时返回 false |

继承自 `semantic_components::SemanticComponentInterface`，因此也提供 `get_state_interface_names()` 返回所申请的接口名。

下面的片段摘自 [diana_robot_state_broadcaster](diana_robot_state_broadcaster.md) 的 `src/diana_robot_state_broadcaster.cpp`，该广播器即使用该类：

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
  // ... 记录错误
  return CallbackReturn::ERROR;
}

// update()
auto& free_state = state_buffer_.get_free_buffer();
free_state.header.stamp = time;
if (!diana_robot_state_->get_values_as_message(free_state)) {
  // ... 记录错误
  return controller_interface::return_type::ERROR;
}

// on_deactivate()
diana_robot_state_->release_interfaces();
```

其中 `state_interface_name_` 为 `"robot_state"`；`arm_prefix` 为空时接口名为 `<robot_type>/robot_state`。缓冲区中的消息在配置阶段已用 `initialize_robot_state_msg()` 初始化。

## DianaRobotModel

通过 `robot_model` 和 `robot_state` 两个接口访问硬件插件持有的动力学模型（`diana_hardware::Model`）。所有方法都基于缓存的机器人状态：第一次读取会等待硬件给出真实状态，之后缓存超过 1 ms 才刷新，刷新时若硬件正占用状态缓冲则沿用上一次的缓存。第一次调用时才查找两个接口，找不到时抛出 `std::runtime_error`。

| 方法 | 说明 |
| --- | --- |
| `DianaRobotModel(const std::string& diana_model_interface_name, const std::string& diana_state_interface_name)` | 两个参数分别为 `robot_model` 和 `robot_state` 接口的完整名称 |
| `std::array<double, 49> getMassMatrix()` | 7x7 质量矩阵，列主序，单位 kg·m² |
| `std::array<double, 7> getCoriolisForceVector()` | 科氏力向量 `c = C * dq`，单位 Nm |
| `std::array<double, 7> getGravityForceVector()` | 重力向量，单位 Nm |
| `std::array<double, 16> getPoseMatrix(const franka::Frame& frame)` | 指定坐标系在基坐标系下的 4x4 位姿矩阵，列主序 |
| `std::array<double, 42> getBodyJacobian(const franka::Frame& frame)` | 6x7 体雅可比，表示在给定坐标系中，列主序 |
| `std::array<double, 42> getZeroJacobian(const franka::Frame& frame)` | 6x7 雅可比，表示在基坐标系中，列主序 |

雅可比的上三行为线速度分量，下三行为角速度分量。

下面的片段摘自 [diana_example_controllers](diana_example_controllers.md) 的 `src/diana/model_example_controller.cpp`：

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

其中 `k_robot_model_interface_name` 和 `k_robot_state_interface_name` 分别为 `"robot_model"` 和 `"robot_state"`，`arm_prefix_` 非空时已带末尾的下划线（`arm_prefix + "_"`）。

## DianaCartesianPoseInterface

下发并读取笛卡尔末端位姿。它申请 16 个 `cartesian_pose_command` 命令接口和 16 个 `cartesian_pose_state` 状态接口，名称为 `<arm_prefix><i>/cartesian_pose_command` 与 `<arm_prefix><i>/cartesian_pose_state`（`i` 为 0 至 15）。当 `command_elbow_active = true` 时，还会申请两个 `elbow_command` 命令接口（`<arm_prefix>joint_3_position/elbow_command`、`<arm_prefix>joint_4_sign/elbow_command`）和两个 `elbow_state` 状态接口（`<arm_prefix>joint_3_position/elbow_state`、`<arm_prefix>joint_4_sign/elbow_state`）。这里的 `arm_prefix` 按原样拼接，不会自动补下划线。

| 方法 | 说明 |
| --- | --- |
| `DianaCartesianPoseInterface(bool command_elbow_active)` 与 `DianaCartesianPoseInterface(const std::string& arm_prefix, bool command_elbow_active)` | 构造函数；`arm_prefix` 为接口名的前缀 |
| `bool setCommand(const Eigen::Quaterniond& quaternion, const Eigen::Vector3d& translation)` | 四元数加平移表示的位姿；肘部激活时返回 false |
| `bool setCommand(const Eigen::Quaterniond& quaternion, const Eigen::Vector3d& translation, const std::array<double, 2>& elbow_command)` | 同上，带肘部；肘部未激活时返回 false |
| `bool setCommand(const std::array<double, 16>& pose_command)` | 列主序 4x4 位姿；肘部激活时返回 false |
| `bool setCommand(const std::array<double, 16>& pose_command, const std::array<double, 2>& elbow)` | 位姿加肘部 `[joint_3_position, joint_4_sign]`；肘部未激活时返回 false |
| `std::array<double, 16> getCommandedPoseMatrix()` | 最近一次命令的位姿 |
| `std::array<double, 16> getCurrentPoseMatrix()` | 来自 `cartesian_pose_state` 接口的当前位姿 |
| `std::tuple<Eigen::Quaterniond, Eigen::Vector3d> getCurrentOrientationAndTranslation()` | 以四元数和平移表示的当前位姿 |
| `std::tuple<Eigen::Quaterniond, Eigen::Vector3d> getCommandedOrientationAndTranslation()` | 以四元数和平移表示的命令位姿 |
| `std::array<double, 2> getCommandedElbowConfiguration()` / `getCurrentElbowConfiguration()` | 肘部值；肘部未激活时抛出 `std::runtime_error` |
| `static std::vector<double> createColumnMajorTransformationMatrix(const Eigen::Quaterniond& quaternion, const Eigen::Vector3d& translation)` | 由四元数和平移生成列主序 4x4 变换矩阵 |

下面的片段摘自 `src/diana/cartesian_elbow_example_controller.cpp`（`k_elbow_activated_` 为 `true`，`arm_prefix_` 非空时带末尾下划线）：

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

// update()：第一个周期记下初始肘部和位姿，之后保持位姿，只改变肘部的关节 3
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
下发笛卡尔位姿会使机器人运动。请相对当前位姿下发小幅、连续的变化，并确保工作空间无人员和障碍物、急停触手可及，参见[安全边界](../../../reference/safety.md)。
```

## DianaCartesianVelocityInterface

下发笛卡尔末端速度。它申请六个 `cartesian_velocity` 命令接口，名称为 `<arm_prefix><axis>/cartesian_velocity`，`<axis>` 依次为 `vx`、`vy`、`vz`、`wx`、`wy`、`wz`；当 `command_elbow_active = true` 时，还会申请两个 `elbow_command` 命令接口和两个 `elbow_state` 状态接口（名称同上）；肘部未激活时不申请任何状态接口。枚举 `VX, VY, VZ, WX, WY, WZ` 给出元素顺序。

| 方法 | 说明 |
| --- | --- |
| `DianaCartesianVelocityInterface(bool command_elbow_active)` 与 `DianaCartesianVelocityInterface(const std::string& arm_prefix, bool command_elbow_active)` | 构造函数，参数含义与位姿接口相同 |
| `bool setCommand(const Eigen::Vector3d& linear_velocity_command, const Eigen::Vector3d& angular_velocity_command)` | 线速度与角速度；肘部激活时返回 false |
| `bool setCommand(const Eigen::Vector3d&, const Eigen::Vector3d&, const std::array<double, 2>& elbow_command)` | 同上，带肘部；肘部未激活时返回 false |
| `std::array<double, 2> getCommandedElbowConfiguration()` | 命令的肘部值；肘部未激活时抛出 `std::runtime_error` |
| `std::array<double, 2> getCurrentElbowConfiguration()` | 当前肘部值；肘部未激活时抛出 `std::runtime_error` |

下面的片段摘自 `src/diana/cartesian_velocity_example_controller.cpp`（`k_elbow_activated_` 为 `false`）：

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
下发笛卡尔速度会使机器人运动。请从很小的速度开始，并确保工作空间无人员和障碍物、急停触手可及，参见[安全边界](../../../reference/safety.md)。
```

```{note}
本页的代码片段改编自 `franka_ros2`，其源码带有 Franka Robotics GmbH 的版权声明（Copyright (c) 2023 Franka Robotics GmbH，Apache License 2.0）。详见[手册概述](/about/overview.md)中的“许可证与第三方声明”。
```
