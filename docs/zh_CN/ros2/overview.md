# ROS 2 概述与版本选择

选择发行版时，应同时核对 Ubuntu、ROS 2 和工作空间中的软件包版本。Humble 与 Jazzy 对应 `diana_ros2` 的不同分支，软件包名和整体结构基本相同，但源码、依赖和部分软件包有差异，例如 Jazzy 支持 Diana Duo 双臂并带有自碰撞检测包。 <!-- jazzy -->
选择发行版时，应同时核对 Ubuntu、ROS 2 和工作空间中的软件包版本。本章对应 `diana_ros2` 的 Humble 分支。 <!-- no-jazzy -->

模型可视化、MoveIt 规划和假硬件演示都不能等同于实机控制验证。使用示例控制器或 MoveIt 前，应同时核对网络、控制器、安全接口和所选机型的配置。

## 基于 FCI

Diana 的 ROS 2 软件包都构建在 FCI 之上。`ros2_control` 硬件接口（Humble 的 `diana_hardware`、Jazzy 的 `diana_hardware`）通过 FCI 以实时周期读取机器人状态并下发指令，控制器、MoveIt 和示例都经由它控制实机。因此 FCI 的网络、实时和安全前提同样适用于 ROS 2，控制模式与数据流见 [FCI 章节](../fci/control_modes.md)。 <!-- jazzy -->
Diana 的 ROS 2 软件包都构建在 FCI 之上。`ros2_control` 硬件接口（`diana_hardware`）通过 FCI 以实时周期读取机器人状态并下发指令，控制器、MoveIt 和示例都经由它控制实机。因此 FCI 的网络、实时和安全前提同样适用于 ROS 2，控制模式与数据流见 [FCI 章节](../fci/control_modes.md)。 <!-- no-jazzy -->

## 夹爪不受支持

Diana 机器人没有配套的夹爪，Diana 的 ROS 2 软件包也不提供夹爪支持。用户可以自行安装夹爪，但这些软件包不包含对应的驱动或控制。源码中仍保留了一些继承自 franka_ros2 的夹爪相关遗留内容，它们不是 Diana 提供的功能，不要使用。各发行版中的遗留内容如下：

- `diana_gripper` 软件包
  - Humble：存在，版本 2.7.0；只有 `CMakeLists.txt`、`package.xml` 和空的 `__init__.py`，随工作空间一起构建，不含节点或启动文件
  - Jazzy：不存在 <!-- jazzy -->
- `diana_bringup` 的 `diana.launch.py` 中的启动参数 `load_gripper`（只能为 `false`，即默认值；不支持 `true`）
  - Humble：作为 xacro 参数 `hand` 传入，并作为参数传给 `ros2_control_node`
  - Jazzy：同 Humble <!-- jazzy -->
- 其他启动文件和配置文件中的 `load_gripper`
  - Humble：`diana.config.yaml` 的字段（`"false"`），由 `example.launch.py` 和 `joint_impedance_with_ik_example_controller.launch.py` 传下去；`diana_gazebo_bringup` 与 `diana_moveit_config` 的启动文件把它作为 xacro 参数 `hand` 传入
  - Jazzy：`diana.config.yaml` 和 `diana_duo.config.yaml` 的字段（`"false"`）；`diana_duo.launch.py`、`diana_gazebo_bringup` 与 `diana_moveit_config` 的启动文件把它作为 xacro 参数 `hand` 传入 <!-- jazzy -->
- `joint_state_publisher` 数据源中的 `diana_gripper/joint_states`
  - Humble：`diana.launch.py` 和 `diana_moveit_config` 的 `moveit.launch.py` 始终包含，没有节点发布该话题
  - Jazzy：不包含 <!-- jazzy -->
- `controllers.yaml` 中的 `gripper_example_controller`
  - Humble：已登记，类型 `diana_example_controllers/GripperExampleController` 不存在，加载会失败
  - Jazzy：不存在 <!-- jazzy -->
- `diana_msgs` 的动作 `Grasp`、`Homing`、`Move` 和消息 `GraspEpsilon`
  - Humble：仅为定义，没有软件包提供或使用它们
  - Jazzy：同 Humble <!-- jazzy -->
- `diana_semantic_components` 中对 `<机器人名称>_hand_tcp` 连杆的处理
  - Humble：URDF 中存在该连杆时，`DianaRobotState` 的末端和刚度坐标系改用它；否则使用 URDF 连杆列表中索引为 8 的连杆
  - Jazzy：同 Humble，否则使用 `<机器人名称>_link8` <!-- jazzy -->
- `joint_impedance_with_ik_example_controller` 的参数 `load_gripper`
  - Humble：只能为 `false`
  - Jazzy：同 Humble；该参数由控制器声明，默认 `false` <!-- jazzy -->

`load_gripper` 只能为 `false`（默认值），不要加载 `gripper_example_controller`，也不要使用上述消息和动作。

## 发行版对比 <!-- jazzy -->

| 项目 | Humble | Jazzy | <!-- jazzy -->
| --- | --- | --- | <!-- jazzy -->
| 平台 | Ubuntu 22.04 | Ubuntu 24.04 | <!-- jazzy -->
| 软件包 | 均为 `diana_*`；另含 `diana_gripper`（不支持，仅构建框架） | 均为 `diana_*`；另含 `diana_selfcollision`（自碰撞检测，供 Diana Duo 使用） | <!-- jazzy -->
| 双臂 Diana Duo | 没有 Duo 的启动文件和配置 | 支持，有 `diana_duo.launch.py` 和 `diana_duo.config.yaml` | <!-- jazzy -->
| 机器人描述 [`diana_description`](diana_description.md)（两个发行版共用） | 通过源码中的 `dependency.repos` 导入 | 通过源码中的 `dependency.repos` 导入 | <!-- jazzy -->
| `diana.config.yaml` 默认命名空间 | `NS_1` | 空 | <!-- jazzy -->
| 文档入口 | [diana_ros2: Humble](humble/index.md) | [diana_ros2: Jazzy](jazzy/index.md) | <!-- jazzy -->

## 共用前提

两个发行版的实机控制都通过 libfranka for diana（FCI）连接机械臂，需要满足相同的前提： <!-- jazzy -->
实机控制都通过 libfranka for diana（FCI）连接机械臂，需要满足以下前提： <!-- no-jazzy -->

- 示教器处于协作模式，FCI 已开启，参见 [FCI 章节](../fci/overview.md)；
- 控制 PC 与控制柜网络连通，参见[网络配置](../programming/network.md)；
- 涉及运动或力矩的操作先完成[安全说明](../reference/safety.md)中的现场检查。

```{important}
Humble 与 Jazzy 的安装源、依赖版本和工作空间不要交叉使用。Diana 机器人的默认地址是 `192.168.10.75`，与[网络配置](../programming/network.md)所述控制柜 A 网口的默认地址一致。接入实机时，应在示教器上确认地址并显式传入 `robot_ip`。 <!-- jazzy -->
Diana 机器人的默认地址是 `192.168.10.75`，与[网络配置](../programming/network.md)所述控制柜 A 网口的默认地址一致。接入实机时，应在示教器上确认地址并显式传入 `robot_ip`。 <!-- no-jazzy -->
```
