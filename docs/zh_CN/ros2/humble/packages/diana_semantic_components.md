# 语义组件

软件包名称：`diana_semantic_components`

## 安装

请参阅 [开发准备](../development.md)。源码仓库为 [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git)（分支 `humble`），本包位于其中的 `diana_semantic_components/` 目录。

## 软件包概述

`diana_semantic_components` 是一个 C++ 库（命名空间 `diana_semantic_components`），把 [diana_hardware](diana_hardware.md) 导出的原始 `ros2_control` 接口封装为带类型的类。控制器借助这些类读取机器人状态、计算动力学模型、下发笛卡尔位姿或速度命令，而无需自己处理接口名称和元素顺序。

| 类 | 头文件 | 封装对象 |
| --- | --- | --- |
| `DianaSemanticComponentInterface` | `diana_semantic_component_interface.hpp` | 基类，负责借用状态与命令接口 |
| `DianaRobotState` | `diana_robot_state.hpp` | `robot_state` 接口，转换为 `diana_msgs/msg/DianaRobotState` |
| `DianaRobotModel` | `diana_robot_model.hpp` | `robot_model` 与 `robot_state` 接口，提供动力学模型访问 |
| `DianaCartesianPoseInterface` | `diana_cartesian_pose_interface.hpp` | `cartesian_pose_command` / `cartesian_pose_state`（及肘部）接口 |
| `DianaCartesianVelocityInterface` | `diana_cartesian_velocity_interface.hpp` | `cartesian_velocity`（及肘部）接口 |

```{figure} ../../../../_static/images/ros2-humble-semantic-components-zh.png
:alt: 语义组件与硬件接口、使用它们的控制器之间的关系
:width: 100%

语义组件的位置：左侧是 `diana_hardware` 导出的接口，中间是本软件包的类，右侧是使用这些类的软件包和示例控制器。
```

本软件包（版本 `2.7.0`）编译为共享库 `diana_semantic_components`。`package.xml` 声明的依赖为 `rclcpp`、`diana_msgs`、`sensor_msgs`、`geometry_msgs`、`hardware_interface`、`controller_interface`、`diana_hardware`、`rclcpp_lifecycle`、`urdf`、`eigen` 和 `libdiana`；`CMakeLists.txt` 要求 `find_package(Diana 1.0.0 REQUIRED)` 并链接 `Diana::Diana`，`franka::RobotState`、`franka::Frame` 等类型来自 libfranka for diana 的头文件。头文件安装在 `include/diana_semantic_components/` 下。

```{tip}
在控制器中请使用语义组件，而不是罗列 `diana3_joint1/position`、`0/cartesian_pose_command` 这样的原始接口名。这些类会生成正确的名称（包含机械臂前缀），按它们期望的顺序返回，并替你检查大小和肘部的使用方式。
```

## 调用流程

无论使用哪个类，在控制器中的用法都遵循同一条流程：在初始化或配置阶段构造类，在接口配置回调中返回它给出的接口名，在激活时把 controller manager 借出的接口交给它，在每个控制周期读写，在停用时释放。

```{figure} ../../../../_static/images/ros2-humble-semantic-flow-zh.png
:alt: 控制器回调与语义组件方法的调用顺序
:width: 80%

控制器各回调的执行顺序（左）与每个回调中调用的语义组件方法（右）。
```

```{note}
`update()` 在实时循环中运行。构造类、解析 URDF 等耗时操作应放在 `on_configure` 中完成，`update()` 里只读写接口。
```

下面按类逐个说明各方法，并给出摘自 `diana_ros2`（分支 `humble`）源码中实际用法的代码片段。

## DianaSemanticComponentInterface

两个笛卡尔命令类（`DianaCartesianPoseInterface`、`DianaCartesianVelocityInterface`）的基类。它是 `ros2_control` 语义组件接口的拷贝，并扩展了对命令接口的访问。

| 方法 | 说明 |
| --- | --- |
| `DianaSemanticComponentInterface(const std::string& name, size_t state_interface_size = 0, size_t command_interface_size = 0)` | 构造函数；`name` 是生成接口名时的默认前缀 |
| `std::vector<std::string> get_state_interface_names()` | 在 `state_interface_configuration()` 中返回的状态接口名；名称列表为空时按 `<name>/1`、`<name>/2`…… 生成 |
| `std::vector<std::string> get_command_interface_names()` | 在 `command_interface_configuration()` 中返回的命令接口名；名称列表为空时按 `<name>/1`、`<name>/2`…… 生成 |
| `bool assign_loaned_state_interfaces(std::vector<hardware_interface::LoanedStateInterface>&)` | 在 `on_activate` 中调用；按 `get_state_interface_names()` 的顺序从借用的接口中取出对应接口，缺少接口时返回 false |
| `bool assign_loaned_command_interfaces(std::vector<hardware_interface::LoanedCommandInterface>&)` | 在 `on_activate` 中调用 |
| `void release_interfaces()` | 在 `on_deactivate` 中调用 |
| `std::vector<double> get_values_state_interfaces() const` | 所有已分配状态接口的当前值 |
| `std::vector<double> get_values_command_interfaces() const` | 所有已分配命令接口的当前值 |
| `bool set_values(const std::vector<double>&)` | 写入所有命令接口；大小不匹配时返回 false |

## DianaRobotState

继承自 `semantic_components::SemanticComponentInterface<diana_msgs::msg::DianaRobotState>`。它申请一个接口 `<robot_name>/robot_state`，并据此填充 [`DianaRobotState`](diana_msgs.md) 消息。

| 方法 | 说明 |
| --- | --- |
| `DianaRobotState(const std::string& name, const std::string& robot_description)` | `name` 是完整接口名，例如 `diana3/robot_state`；机器人名取自第一个 `/` 之前的部分，`name` 为空时取 URDF 中的机器人名。会解析 URDF，解析失败时抛出 `std::runtime_error` |
| `void initialize_robot_state_msg(diana_msgs::msg::DianaRobotState& message)` | 按 URDF 中的转动关节设置关节名称和数组大小，并按 URDF 连杆设置 `frame_id` 字段；每个消息对象在第一次填充前调用一次 |
| `bool get_values_as_message(diana_msgs::msg::DianaRobotState& message)` | 把当前机器人状态转换到 `message`；接口未分配时返回 false 并记录错误 |

基坐标系的 `frame_id` 取 URDF 的根连杆；法兰和负载坐标系取 URDF 连杆列表（从根连杆开始按连杆树遍历）中索引为 8 的连杆，末端和刚度坐标系默认也使用该连杆。URDF 中存在 `<机器人名称>_hand_tcp` 连杆时，末端和刚度坐标系改用该连杆；这只适用于带夹爪的机器人描述，Diana 不支持夹爪，见[夹爪不受支持](../../overview.md)。

[diana_robot_state_broadcaster](diana_robot_state_broadcaster.md) 使用的就是这个类，下面的片段摘自它的源码：

```cpp
// 摘自 diana_robot_state_broadcaster/src/diana_robot_state_broadcaster.cpp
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

继承自 `semantic_components::SemanticComponentInterface<diana_hardware::Model>`。它申请两个接口，并提供所连机器人动力学模型的访问。

| 方法 | 说明 |
| --- | --- |
| `DianaRobotModel(const std::string& diana_model_interface_name, const std::string& diana_state_interface_name)` | 完整名称，例如 `diana3/robot_model` 和 `diana3/robot_state`；默认构造函数已删除 |
| `std::array<double, 49> getMassMatrix()` | 7x7 质量矩阵，列主序，kg m^2 |
| `std::array<double, 7> getCoriolisForceVector()` | 科氏力向量，Nm |
| `std::array<double, 7> getGravityForceVector()` | 重力向量，Nm |
| `std::array<double, 16> getPoseMatrix(const franka::Frame& frame)` | 某坐标系在基坐标系下的 4x4 位姿，列主序 |
| `std::array<double, 42> getBodyJacobian(const franka::Frame& frame)` | 相对于给定坐标系的 6x7 本体雅可比，列主序 |
| `std::array<double, 42> getZeroJacobian(const franka::Frame& frame)` | 相对于基坐标系的 6x7 雅可比，列主序 |

两个接口背后的指针在第一次调用时解析。如果接口尚未分配，这些方法会抛出 `std::runtime_error`。下面的片段摘自 `model_example_controller`：

```cpp
// 摘自 diana_example_controllers/src/model_example_controller.cpp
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

下发并读取笛卡尔末端位姿。它申请 16 个 `cartesian_pose_command` 命令接口和 16 个 `cartesian_pose_state` 状态接口（`<arm_prefix>0` ... `<arm_prefix>15`）。当 `command_elbow_active = true` 时，还会申请两个 `elbow_command` 命令接口和两个 `elbow_state` 状态接口（`joint_3_position`、`joint_4_sign`）。

| 方法 | 说明 |
| --- | --- |
| `DianaCartesianPoseInterface(bool command_elbow_active)` 与 `DianaCartesianPoseInterface(const std::string& arm_prefix, bool command_elbow_active)` | 构造函数；`arm_prefix` 原样加在接口名前面（示例控制器传入的值已带下划线，例如 `left_`），单参数版本等同于 `arm_prefix` 为空 |
| `bool setCommand(const std::array<double, 16>& pose_command)` | 列主序 4x4 位姿；肘部激活时返回 false |
| `bool setCommand(const std::array<double, 16>& pose_command, const std::array<double, 2>& elbow)` | 位姿加肘部 `[joint_3_position, joint_4_sign]`；肘部未激活时返回 false |
| `bool setCommand(const Eigen::Quaterniond& quaternion, const Eigen::Vector3d& translation)` | 姿态与位置；肘部不得激活 |
| `bool setCommand(const Eigen::Quaterniond&, const Eigen::Vector3d&, const std::array<double, 2>& elbow_command)` | 同上，带肘部；肘部必须激活 |
| `std::array<double, 16> getCommandedPoseMatrix()` | 最近一次命令的位姿 |
| `std::array<double, 16> getCurrentPoseMatrix()` | 来自 `cartesian_pose_state` 接口的当前位姿 |
| `std::tuple<Eigen::Quaterniond, Eigen::Vector3d> getCurrentOrientationAndTranslation()` | 以四元数和平移表示的当前位姿 |
| `std::tuple<Eigen::Quaterniond, Eigen::Vector3d> getCommandedOrientationAndTranslation()` | 以四元数和平移表示的命令位姿 |
| `std::array<double, 2> getCommandedElbowConfiguration()` / `getCurrentElbowConfiguration()` | 肘部值；肘部未激活时抛出 `std::runtime_error` |
| `static std::vector<double> createColumnMajorTransformationMatrix(const Eigen::Quaterniond&, const Eigen::Vector3d&)` | 构造列主序矩阵的辅助函数 |

下面的片段摘自 `cartesian_elbow_example_controller`（肘部激活）：

```cpp
// 摘自 diana_example_controllers/src/cartesian_elbow_example_controller.cpp
// 头文件中：const bool k_elbow_activated_{true};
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
下发笛卡尔位姿会使机器人运动。请相对当前位姿下发小幅、连续的变化，并确保工作空间无人员和障碍物、急停触手可及，参见[安全边界](../../../reference/safety.md)。
```

## DianaCartesianVelocityInterface

下发笛卡尔末端速度。它申请六个 `cartesian_velocity` 命令接口（`<arm_prefix>vx`、`vy`、`vz`、`wx`、`wy`、`wz`）；当 `command_elbow_active = true` 时，还会申请两个 `elbow_command` 接口和两个 `elbow_state` 状态接口。枚举 `VX, VY, VZ, WX, WY, WZ` 给出元素顺序。

| 方法 | 说明 |
| --- | --- |
| `DianaCartesianVelocityInterface(bool command_elbow_active)` 与 `DianaCartesianVelocityInterface(const std::string& arm_prefix, bool command_elbow_active)` | 构造函数，参数含义与位姿接口相同 |
| `bool setCommand(const Eigen::Vector3d& linear_velocity_command, const Eigen::Vector3d& angular_velocity_command)` | 基坐标系下的线速度（m/s）与角速度（rad/s）；肘部不得激活 |
| `bool setCommand(const Eigen::Vector3d&, const Eigen::Vector3d&, const std::array<double, 2>& elbow_command)` | 同上，带肘部；肘部必须激活 |
| `std::array<double, 2> getCommandedElbowConfiguration()` | 命令的肘部值；肘部未激活时抛出 `std::runtime_error` |
| `std::array<double, 2> getCurrentElbowConfiguration()` | 当前肘部值；肘部未激活时抛出 `std::runtime_error` |

下面的片段摘自 `cartesian_velocity_example_controller`（肘部未激活）：

```cpp
// 摘自 diana_example_controllers/src/cartesian_velocity_example_controller.cpp
// 头文件中：const bool k_elbow_activated_{false};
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

## 转换工具

`translation_utils.hpp`（命名空间 `diana_semantic_components::translation`）包含 `DianaRobotState` 使用的转换辅助函数：`errorsToMessage`、`toWrench`、`toTwist`、`toAccel`、`toPose`、`toInertia`、`toCollisionIndicators`、`toElbow` 和 `updateTimeStamps`。它位于 `src/` 目录，属于内部实现细节，不在安装的头文件之列。

```{note}
本页的代码片段摘自 `diana_ros2`，其源码沿用了 franka_ros2 的结构并带有 Franka Robotics GmbH 的版权声明（Copyright (c) 2023 Franka Robotics GmbH，Apache License 2.0）；改编部分 Copyright (c) 2026 Agile Robots SE。详见[手册概述](/about/overview.md)中的“许可证与第三方声明”。
```
