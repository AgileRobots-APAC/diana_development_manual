# MoveIt 配置

软件包名称：`diana_moveit_config`

## 安装

请参阅 [开发准备](../development.md)。

## 软件包概述

`diana_moveit_config` 提供 Diana 机械臂的 MoveIt 2 配置和启动文件（`package.xml` 描述：“Contains Moveit2 configuration files for Diana robots”，当前版本 `3.5.3`），包含：

- 六个启动文件：
  - `launch/moveit.launch.py`：单臂完整的 MoveIt 栈，含 `ros2_control` 和 RViz。
  - `launch/move_group.launch.py`：单臂的 `move_group` 节点（可选 RViz），供其他启动文件包含。
  - `launch/moveit_gazebo.launch.py`：单臂 MoveIt 加 Gazebo 仿真。
  - `launch/moveit_duo.launch.py`：双臂（Diana Duo）完整的 MoveIt 栈。
  - `launch/move_group_duo.launch.py`：双臂的 `move_group` 节点（可选 RViz），供其他启动文件包含。
  - `launch/moveit_duo_gazebo.launch.py`：双臂 MoveIt 加 Gazebo 仿真。
- 按机型划分的配置目录 `config/diana3`、`config/diana7` 和 `config/diana7g2`，各含 6 个 yaml 文件（`controllers.yaml`、`joint_limits.yaml`、`kinematics.yaml`、`ompl_planning.yaml`、`ros_controllers.yaml`、`ros_controllers_fake.yaml`）。
- RViz 配置 `rviz/moveit_diana3.rviz`、`rviz/moveit_diana7.rviz`、`rviz/moveit_diana7g2.rviz`、`rviz/moveit_diana_duo.rviz` 和 `rviz/moveit_diana_duo_gazebo.rviz`。
- 脚本 `scripts/wait_for_gazebo_planning_scene.py` 和 `scripts/wait_for_gazebo_duo_planning_scene.py`：在 Gazebo 场景中等待 `joint_states` 与 MoveIt 规划场景一致后再打开 RViz。

机器人描述（URDF/xacro）和语义描述（SRDF/xacro）**不在本包内**：单臂启动文件从 `diana_bringup` 读取 `urdf/diana.urdf.xacro`，并从 `diana_description` 读取 `robots/<robot_type>/<robot_type>.srdf.xacro`；双臂读取 `diana_bringup` 的 `urdf/diana_duo.urdf.xacro` 和 `diana_description` 的 `robots/<robot_type>_duo/<robot_type>_duo.srdf.xacro`。`diana_description` 通过源码中的 `dependency.repos` 导入，参见[开发准备](../development.md)。

```{note}
`moveit.launch.py` 和 `moveit_duo.launch.py` 自身会启动 `ros2_control_node`、`robot_state_publisher`、`joint_state_publisher` 等节点，因此它们是独立的完整栈。不要在同一台机器人上同时再运行 [diana_bringup](diana_bringup.md) 的启动文件。
```

## Move Group

单臂的规划组名称为 `<robot_type>_arm`，其中 `<robot_type>` 为启动参数 `robot_type` 的取值。本包有 `config/<robot_type>/` 目录的 `robot_type` 取值只有以下三个：

| `robot_type` | 规划组 | 配置目录 | 轨迹控制器（`controllers.yaml`） | 关节 |
| --- | --- | --- | --- | --- |
| `diana3` | `diana3_arm` | `config/diana3/` | `diana3_arm_controller` | `diana3_joint1` ... `diana3_joint7` |
| `diana7` | `diana7_arm` | `config/diana7/` | `diana7_arm_controller` | `diana7_joint1` ... `diana7_joint7` |
| `diana7g2` | `diana7g2_arm` | `config/diana7g2/` | `diana7g2_arm_controller` | `diana7g2_joint1` ... `diana7g2_joint7` |

三个目录的 yaml 文件结构一致，只有机型名前缀和 `joint_limits.yaml` 中的加速度限制不同。启动文件按 `robot_type` 读取 `config/<robot_type>/` 下的 yaml，其他取值没有对应的配置目录，无法启动。双臂时规划组、控制器和关节名称都加上臂前缀，例如 `left_diana7g2_arm`、`left_diana7g2_arm_controller` 和 `left_diana7g2_joint1`。

MoveIt 通过 `MoveItSimpleControllerManager` 把轨迹交给 `FollowJointTrajectory` 动作（动作命名空间 `follow_joint_trajectory`，单臂配置中 `default: true`）。

## 使用方法

### 启动参数

`moveit.launch.py` 声明以下参数（均可通过 `name:=value` 传入）。`robot_type` 和 `robot_ip` 在启动文件中虽有默认值，但请在每条命令中显式传入：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | `diana3`（请显式传入） | 机型：`diana3`、`diana7` 或 `diana7g2`，与所用机器人一致 |
| `robot_ip` | `192.168.10.75`（请显式传入） | 机器人的主机名或 IP 地址（Diana 控制器 A 网口的默认地址为 `192.168.10.75`）。使用模拟硬件时不会连接该地址 |
| `namespace` | 空 | `move_group`、RViz、`robot_state_publisher`、`ros2_control_node`、`joint_state_publisher` 和控制器 spawner 所在的命名空间 |
| `load_gripper` | `false` | 继承自 franka_ros2 的遗留参数，只能为 `false`（不支持 `true`）；作为 xacro 参数 `hand` 传给 URDF 和 SRDF，见[夹爪不受支持](../../overview.md) |
| `ee_id` | `diana_hand` | 末端执行器 ID，可选 `none`、`diana_hand`、`cobot_pump` |
| `use_fake_hardware` | `false` | 使用模拟硬件，不连接机器人 |
| `fake_sensor_commands` | `false` | 传给 xacro 的模拟传感器命令开关，仅在 `use_fake_hardware` 为 `true` 时有效 |
| `db` | `False` | 数据库开关，启动文件中未使用 |
| `use_rviz` | `true` | 是否启动 RViz（使用 `rviz/moveit_<robot_type>.rviz`） |

`moveit.launch.py` 会启动以下节点：`move_group`（`moveit_ros_move_group`）、`rviz2`（`use_rviz` 为 `true` 时）、`robot_state_publisher`、`ros2_control_node`（`joint_states` 重映射为 `diana/joint_states`，该进程退出时整个 launch 随之关闭）、`joint_state_publisher`（汇总 `diana/joint_states`，30 Hz），并用 `controller_manager spawner` 加载 `<robot_type>_arm_controller` 和 `joint_state_broadcaster`；`use_fake_hardware` 为 `false` 时还会加载 `diana_robot_state_broadcaster`。`ros2_control_node` 的参数文件在模拟硬件时为 `ros_controllers_fake.yaml`，否则为 `ros_controllers.yaml`。启动时会把 RViz 配置中的 `Move Group Namespace` 设为 `namespace` 对应的值，写入临时副本后再交给 RViz。

### 模拟硬件

不连接机器人，用模拟硬件验证 MoveIt 配置。模拟硬件不会连接 `robot_ip`：

```bash
ros2 launch diana_moveit_config moveit.launch.py robot_type:=diana7g2 robot_ip:=192.168.10.75 use_fake_hardware:=true
```

启动后在 RViz 中启用 `MotionPlanning` 显示，`Planning Group` 选择 `<robot_type>_arm`，设置目标位姿后点击 Plan / Execute。模拟硬件下轨迹控制器使用 `position` 命令接口，`mock_components/GenericSystem` 把命令直接写回状态，因此模型会跟随轨迹运动。没有图形环境时加上 `use_rviz:=false`，`move_group` 节点会提供标准的 MoveIt `MoveGroup` 动作。

### 实机

```bash
ros2 launch diana_moveit_config moveit.launch.py robot_type:=diana7g2 robot_ip:=<robot-ip> use_fake_hardware:=false
```

```{warning}
实机命令会让机械臂执行 MoveIt 规划出的轨迹。执行前请保证机械臂工作空间内无人员和障碍物、急停触手可及、机器人已满足控制模式和网络前提，并先用低速度比例在 RViz 中检查规划路径。详细要求请参阅 [安全边界](../../../reference/safety.md)、[网络配置](../../../programming/network.md) 和 [FCI 概述](../../../fci/overview.md)。
```

### Gazebo 仿真

`moveit_gazebo.launch.py` 把单臂 MoveIt 和 Gazebo 仿真一起启动：

```bash
ros2 launch diana_moveit_config moveit_gazebo.launch.py robot_type:=diana7g2
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | `diana3` | `diana3`、`diana7` 或 `diana7g2` |
| `use_rviz` | `true` | 是否启动 RViz |
| `gz_args` | `-r empty.sdf` | 转发给 Gazebo 的参数 |

它用 `diana_gazebo_bringup` 的 `urdf/diana.gazebo.urdf.xacro`（`gazebo_effort` 为 `false`）只展开一次机器人描述，并把同一份描述传给 `gazebo_diana_arm_example_controller.launch.py`（控制器为 `<robot_type>_arm_controller`，不启动其 RViz）和 `move_group.launch.py`（`use_sim_time` 为 `true`）。Gazebo 侧的说明见 [diana_gazebo_bringup](diana_gazebo_bringup.md)。

### 双臂

`moveit_duo.launch.py` 读取 `diana_bringup` 的双臂配置文件（条目 `DIANA_DUO`，见 [diana_bringup](diana_bringup.md)），启动 Diana Duo 的完整 MoveIt 栈：

```bash
ros2 launch diana_moveit_config moveit_duo.launch.py
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_config_file` | `diana_duo.config.yaml` | 只给文件名时在 `diana_bringup` 的 `config` 目录中查找，也可以给路径 |
| `use_rviz` | 空 | 非空时覆盖配置文件中的 `use_rviz` |

型号、前缀和 IP 都取自配置文件；传入 `robot_type`、`robot_ip`、`robot_ips` 或 `rviz` 会报错。`robot_types` 必须是两个相同的受支持型号，`arm_prefixes` 必须是两个不同的非空前缀；使用真实硬件时 `robot_ips` 必须是两个不同的地址，`thread_priority` 必须为 98 或 99（controller manager 使用优先级 97）。该文件启动 `robot_state_publisher`、`ros2_control_node`、`joint_state_publisher`，加载 `joint_state_broadcaster` 和每条臂的 `<prefix>_<robot_type>_arm_controller`（模拟硬件时使用 `position` 命令接口，真实硬件时使用 `effort` 命令接口并沿用 `ros_controllers.yaml` 中的增益），并包含 `move_group_duo.launch.py`（RViz 配置 `moveit_diana_duo.rviz`）。

`moveit_duo_gazebo.launch.py` 把双臂 MoveIt 和 Gazebo 仿真一起启动：

```bash
ros2 launch diana_moveit_config moveit_duo_gazebo.launch.py
```

它的参数为 `robot_config_file`（默认 `diana_duo.config.yaml`）、`use_rviz`（默认 `true`）和 `gz_args`（默认 `-r`）。配置文件中的两台机械臂必须是同一受支持型号，`arm_prefixes` 必须为 `['left', 'right']`，`namespace` 必须为空。它用 `diana_duo.gazebo.urdf.xacro`（`gazebo_effort` 为 `false`）展开描述，以 `controller_mode:=trajectory` 包含 `gazebo_diana_duo_example_controller.launch.py`，并包含 `move_group_duo.launch.py`（`use_sim_time` 为 `true`，RViz 配置 `moveit_diana_duo_gazebo.rviz`）。

双臂的 `move_group_duo.launch.py` 把单臂的 `kinematics.yaml`、`joint_limits.yaml` 和 `ompl_planning.yaml` 按臂前缀展开，`moveit_manage_controllers` 为 `False`。

## 配置文件

三个机型目录（以 `config/<robot_type>/` 表示）中各有以下文件：

::::{list-table}
:header-rows: 1
:widths: 24 76

* - 文件
  - 内容
* - `kinematics.yaml`
  - `<robot_type>_arm` 的运动学求解器：
    - 求解器：`kdl_kinematics_plugin/KDLKinematicsPlugin`
    - `kinematics_solver_search_resolution: 0.005`
    - `kinematics_solver_timeout: 0.005`
* - `joint_limits.yaml`
  - 规划用的默认比例和关节 1 至 7 的加速度限制：
    - `default_velocity_scaling_factor: 0.1`、`default_acceleration_scaling_factor: 0.1`
    - `has_acceleration_limits: true`，`max_acceleration` 取 SDK 关节加速度上限的 50%，见下表；位置和速度限位沿用 `diana_description`
* - `ompl_planning.yaml`
  - OMPL 的 `planner_configs` 以及 `<robot_type>_arm` 和 `<robot_type>_arm_hand` 可用的规划器列表
* - `controllers.yaml`
  - MoveIt 的 `MoveItSimpleControllerManager` 配置：
    - 控制器：`<robot_type>_arm_controller`
    - 动作命名空间：`follow_joint_trajectory`
    - 类型：`FollowJointTrajectory`
    - 关节 1 至 7
* - `ros_controllers.yaml`
  - 真实硬件的 ros2_control 配置：
    - 更新率 1000 Hz，`thread_priority` 为 97，`overruns` 的 `manage` 与 `print_warnings` 均为 `false`
    - `<robot_type>_arm_controller`：`joint_trajectory_controller/JointTrajectoryController`，命令接口 `effort`，状态接口 `position`、`velocity`
    - `joint_state_broadcaster`
    - `diana_robot_state_broadcaster`（参数 `robot_type` 为对应机型，`arm_prefix` 为空）
* - `ros_controllers_fake.yaml`
  - 模拟硬件的 ros2_control 配置：
    - 更新率 1000 Hz
    - `<robot_type>_arm_controller`：`joint_trajectory_controller/JointTrajectoryController`，命令接口 `position`，状态接口 `position`、`velocity`
    - `joint_state_broadcaster`
    - `diana_robot_state_broadcaster`
::::

`joint_limits.yaml` 中关节 1 至 7 的 `max_acceleration`（rad/s²）：

| 机型 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `diana3` | 3.93 | 3.93 | 3.93 | 3.93 | 4.71 | 4.71 | 5.76 |
| `diana7` | 4.71 | 4.71 | 5.50 | 5.50 | 7.07 | 7.07 | 7.07 |
| `diana7g2` | 4.71 | 4.71 | 5.50 | 5.50 | 6.28 | 7.07 | 7.07 |

`ros_controllers.yaml` 中轨迹控制器的增益（`i` 均为 0，`i_clamp` 均为 1），三个机型相同：

| 关节 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `p` | 600 | 600 | 600 | 600 | 250 | 150 | 50 |
| `d` | 30 | 30 | 30 | 30 | 10 | 10 | 5 |

单臂启动文件在代码中另外设定了：规划插件 `ompl_interface/OMPLPlanner`、`start_state_max_bounds_error: 0.1`、请求适配器（`ResolveConstraintFrames`、`ValidateWorkspaceBounds`、`CheckStartStateBounds`、`CheckStartStateCollision`）、响应适配器（`AddTimeOptimalParameterization`、`ValidateSolution`、`DisplayMotionPath`）、轨迹执行参数（`moveit_manage_controllers: True`、`allowed_execution_duration_scaling: 1.2`、`allowed_goal_duration_margin: 0.5`、`allowed_start_tolerance: 0.01`）以及规划场景监视器的四个 `publish_*` 开关（均为 `True`）。

## `move_group.launch.py`

`move_group.launch.py` 启动 `move_group` 节点，并读取与 `moveit.launch.py` 相同的 `config/<robot_type>/` 下的 yaml。它不启动 `ros2_control_node` 或控制器，不能单独构成完整的栈；[diana_bringup](diana_bringup.md) 中的 `diana.joint_impedance_with_ik_example_controller.launch.py` 和本包的 `moveit_gazebo.launch.py` 会包含它。机器人描述由 `diana_bringup` 的 `urdf/diana.urdf.xacro` 生成，也可以由 `diana_gazebo_description_xml` 或 `robot_description_file` 直接给出。该启动文件声明以下参数：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | `diana3` | 机型：`diana3`、`diana7` 或 `diana7g2` |
| `robot_ip` | `192.168.10.75` | 机器人的主机名或 IP 地址 |
| `namespace` | 空 | `move_group` 和 RViz 的命名空间 |
| `load_gripper` | `false` | 继承自 franka_ros2 的遗留参数，只能为 `false`（不支持 `true`）；作为 xacro 参数 `hand` 传给 URDF 和 SRDF，见[夹爪不受支持](../../overview.md) |
| `ee_id` | `diana_hand` | 末端执行器 ID，可选 `none`、`diana_hand`、`cobot_pump` |
| `use_fake_hardware` | `false` | 传给 xacro 的模拟硬件开关 |
| `fake_sensor_commands` | `false` | 传给 xacro 的模拟传感器命令开关 |
| `arm_prefix` | 空 | 机械臂前缀（用于区分多条机械臂）；非空时，yaml 中的机型名会被替换为 `<arm_prefix>_<robot_type>` |
| `db` | `False` | 数据库开关，启动文件中未使用 |
| `use_sim_time` | `false` | `move_group` 和 RViz 是否使用仿真时间 |
| `use_rviz` | `false` | 是否启动 RViz（`rviz/moveit_<robot_type>.rviz`） |
| `robot_description_file` | 空 | 可选的 URDF 文件路径，非空时代替 xacro 生成的描述 |

在 Gazebo 中（传入了 `diana_gazebo_description_xml`）且 `use_rviz` 为 `true` 时，它先运行 `wait_for_gazebo_planning_scene.py`，等 `joint_states` 与 MoveIt 规划场景一致后再启动 RViz；等待失败则跳过 RViz。

如需更换逆运动学求解器，修改 `config/<robot_type>/kinematics.yaml` 中的 `kinematics_solver` 即可。
