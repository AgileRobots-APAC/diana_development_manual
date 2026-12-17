# Gazebo 仿真

软件包名称：`diana_gazebo_bringup`

## 安装

请参阅 [开发准备](../development.md)。Gazebo 仿真还需要 `diana_gazebo_bringup` 在 `package.xml` 中声明的运行依赖，主要有 `ros_gz`、`sdformat_urdf`、`joint_state_publisher_gui`、`gz_ros2_control`、`ros2controlcli`、`joint_trajectory_controller`、`joint_state_broadcaster`，以及 `diana_gazebo_hardware`、`diana_description`、`diana_hardware` 和 `diana_example_controllers`。`rosdep install` 会安装其中来自 apt 的部分。

双臂仿真的 `with_sensors:=true` 选项还要用到 `franka_vision_and_manipulation_kit`、`robotiq_description`、`zed_description` 和 `realsense2_description`，这些包不在 `package.xml` 中。其中只有 `zed_description` 由 `dependency.repos` 导入，其余请自行确认已在工作空间中提供。

## 软件包概述

`diana_gazebo_bringup` 位于源码的 `diana_gazebo/` 目录下，与 `diana_gazebo_hardware` 一起构成 Jazzy 版的 Gazebo 仿真支持（`package.xml` 描述：“Launch files, worlds, urdf-xacro and config assets for running Diana robots in Gazebo”，当前版本 `3.4.1`）。它提供：

- `launch/`：`visualize_diana_robot.launch.py`（模型可视化）、`gazebo_diana_arm_example_controller.launch.py`（单臂示例控制器仿真）和 `gazebo_diana_duo_example_controller.launch.py`（双臂示例控制器仿真）。
- `config/`：单臂按机型划分的 `diana3_gazebo_controllers.yaml`、`diana7_gazebo_controllers.yaml`、`diana7g2_gazebo_controllers.yaml`，双臂使用的 `controllers.yaml` 和 `duo_trajectory_controllers.yaml`。
- `urdf/`：单臂入口 `diana.gazebo.urdf.xacro`，双臂入口 `diana_duo.gazebo.urdf.xacro` 和 `diana_duo_with_sensors.gazebo.urdf.xacro`，以及它们包含的 `diana_gazebo_hardware_plugins.xacro`、`diana_duo.ros2_control.xacro`、`diana_gazebo_contact_properties.xacro` 和 `sensors.xacro`。
- `worlds/`：`robot_with_sensors.sdf` 和 `sensor_demo_world.sdf`。
- `rviz/`：`diana.visualize.rviz` 和 `diana_duo.visualize.rviz`。

启动文件通过 `ros_gz_sim` 的 `gz_sim.launch.py` 启动 Gazebo Sim，用 `ros_gz_sim create` 从 `/robot_description` 话题生成机器人，并通过 `ros_gz_bridge` 的 `parameter_bridge` 桥接 `/clock`，同时启动 `robot_state_publisher`（`use_sim_time` 为 `true`）、控制器和 RViz。启动前会把 `GZ_SIM_RESOURCE_PATH` 设为 `diana_description` 所在目录的上级目录。机器人模型来自 `diana_description`，通过源码中的 `dependency.repos` 导入，参见[开发准备](../development.md)。

```{note}
Gazebo 中使用的是仿真硬件接口，而不是真实机器人的硬件接口。`gazebo_effort` 为 `true` 时使用 `diana_gazebo_hardware` 插件，否则使用 `gz_ros2_control/GazeboSimSystem`，见下文 `diana_gazebo_hardware` 一节。
```

## 使用方法

### 模型可视化

```bash
ros2 launch diana_gazebo_bringup visualize_diana_robot.launch.py robot_type:=diana7g2
```

该文件启动 Gazebo（`empty.sdf -r`，写在文件中）、`robot_state_publisher`（使用 `diana_description` 的 `robots/<robot_type>/<robot_type>.urdf.xacro`，并传入 `robot_type`、`hand`、`ee_id` 和 `gazebo:=true`）、生成机器人、桥接 `/clock`，并启动 RViz（`rviz/diana.visualize.rviz`，固定坐标系 `world`）和 `joint_state_publisher`（30 Hz）。生成的模型不含 `ros2_control` 描述，因此不加载任何控制器。

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | `diana3`（请显式传入） | `diana3`、`diana7` 或 `diana7g2`，与所用机型一致 |
| `namespace` | 空 | 生成节点、RViz 和 `joint_state_publisher` 的命名空间 |
| `load_gripper` | `false` | 继承自 franka_ros2 的遗留参数，只能为 `false`（不支持 `true`）；作为 xacro 参数 `hand` 传入，见[夹爪不受支持](../../overview.md) |
| `diana_hand` | `diana_hand` | 末端执行器 ID（作为 `ee_id` 传给 xacro） |

### 单臂示例控制器仿真

```bash
ros2 launch diana_gazebo_bringup gazebo_diana_arm_example_controller.launch.py \
  robot_type:=diana7g2 controller:=joint_impedance_example_controller
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | `diana3`（请显式传入） | `diana3`、`diana7` 或 `diana7g2`，与所用机型一致 |
| `controller` | `gravity_compensation_example_controller` | 要启动的控制器名，取自 [diana_example_controllers](diana_example_controllers.md)，且必须在该机型的 `<robot_type>_gazebo_controllers.yaml` 中声明 |
| `namespace` | 空 | 生成节点和 RViz 的命名空间 |
| `load_gripper` | `false` | 继承自 franka_ros2 的遗留参数，只能为 `false`（不支持 `true`）；作为 xacro 参数 `hand` 传入，见[夹爪不受支持](../../overview.md) |
| `diana_hand` | `diana_hand` | 末端执行器 ID（作为 `ee_id` 传给 xacro） |
| `gz_args` | `-r empty.sdf` | 转发给 `gz_sim.launch.py` 的 Gazebo 参数 |
| `rviz` | `true` | 是否启动 RViz（`rviz/diana.visualize.rviz`，固定坐标系 `world`） |
| `gazebo_effort` | `true` | 是否在命令接口中加入 `effort`；为 `true` 时使用 `diana_gazebo_hardware` 插件 |

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-gazebo-bringup.webm" type="video/webm">
</video>
```

上面的录屏是该命令的运行结果：`diana7g2` 在 Gazebo 中运行 `joint_impedance_example_controller`。

该启动文件的流程：

1. 设置 `GZ_SIM_RESOURCE_PATH`，用 `gz_args` 启动 Gazebo，并桥接 `/clock`。
2. 用 `urdf/diana.gazebo.urdf.xacro`（传入 `robot_type`、`hand`、`ee_id` 和 `gazebo_effort`）生成机器人描述，由 `robot_state_publisher` 发布；若上层启动文件传入了 `diana_gazebo_description_xml`，则直接使用该描述。
3. 生成进程结束后，用一个 `controller_manager spawner` 启动 `joint_state_broadcaster` 和所选控制器（`--controller-manager /controller_manager`、`--controller-manager-timeout 60`），参数取自 `config/<robot_type>_gazebo_controllers.yaml`。

```{important}
`controller` 必须是该机型控制器文件中已声明的名称，见“控制器配置”一节。
```

### 双臂示例控制器仿真

```bash
ros2 launch diana_gazebo_bringup gazebo_diana_duo_example_controller.launch.py robot_type:=diana7g2
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | `diana7` | 两台机械臂共用的型号：`diana3`、`diana7` 或 `diana7g2` |
| `left_robot_type`、`right_robot_type` | 空 | 左、右臂型号，为空时取 `robot_type`；两臂可以是不同型号 |
| `namespace` | 空 | 只能为空或 `/`，双臂仿真要求使用根命名空间 |
| `load_gripper` | `false` | 继承自 franka_ros2 的遗留参数，只能为 `false`（不支持 `true`）；作为 xacro 参数 `hand` 传入，见[夹爪不受支持](../../overview.md) |
| `diana_hand` | `diana_hand` | 末端执行器 ID（作为 `ee_id` 传给 xacro） |
| `with_sensors` | `false` | 为 `true` 时使用带视觉与操作套件传感器的模型 `diana_duo_with_sensors.gazebo.urdf.xacro`。此模式下两条机械臂在该文件中固定为 `diana7`（`left_robot_type`/`right_robot_type` 不改变传感器模型），并强制不带手爪 |
| `world` | 空 | `worlds/` 下的 SDF 世界文件名（如 `sensor_demo_world.sdf`）；为空时 `with_sensors` 为 `true` 用 `robot_with_sensors.sdf`，否则用 `empty.sdf` |
| `gz_args` | `-r` | 附加在世界文件之后转发给 `gz_sim.launch.py` 的 Gazebo 参数 |
| `rviz` | `true` | 是否启动 RViz（`rviz/diana_duo.visualize.rviz`，固定坐标系 `world`） |
| `gazebo_effort` | `true` | 是否在命令接口中加入 `effort`；为 `true` 时使用 `diana_gazebo_hardware` 插件 |
| `controller_mode` | `impedance` | `impedance` 或 `trajectory`，见下文 |
| `diana_gazebo_description_xml` | 空 | 可选的共享机器人描述，供上层启动文件（如 `moveit_duo_gazebo.launch.py`）传入 |

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-gazebo-duo.webm" type="video/webm">
</video>
```

上面的录屏是该命令的运行结果：Gazebo 中的 `diana7g2` 双臂模型，使用默认的 `controller_mode`（`impedance`）。

该启动文件的流程：

1. 校验命名空间和型号，设置 `GZ_SIM_RESOURCE_PATH`（`with_sensors` 为 `true` 时另加上述传感器描述包），启动 Gazebo 并桥接 `/clock`；`with_sensors` 为 `true` 时还桥接 `/left_wrist_camera`、`/right_wrist_camera` 和 `/head_camera` 的 `image_raw` 与 `camera_info` 话题。
2. 用 `urdf/diana_duo.gazebo.urdf.xacro`（或带传感器的版本）生成双臂描述并发布，再在 `z = 0.05` 处生成机器人。
3. 用 `ros2 topic pub` 以 10 Hz、`best_effort` 方式向 `/collision_detected` 发布 `std_msgs/msg/Bool` 的 `data: false`（进程名 `gazebo_collision_detected_stub`），作为双臂阻抗示例在仿真中的兼容替身；它不做任何碰撞检测，不得用于真实硬件。
4. 生成成功后启动 `joint_state_broadcaster`（参数取自 `config/controllers.yaml`），再按 `controller_mode` 加载控制器：
   - `impedance`：加载 `diana_duo_joint_impedance_example_controller`，其 `robot_types` 以及两臂拼接的 `k_gains`、`d_gains` 通过 `--controller-ros-args` 传入，增益取自各臂 `<robot_type>_gazebo_controllers.yaml` 中的 `joint_impedance_example_controller`。
   - `trajectory`：要求 `gazebo_effort:=false`，按 `config/duo_trajectory_controllers.yaml` 加载 `left_<robot_type>_arm_controller` 和 `right_<robot_type>_arm_controller` 两个轨迹控制器。

双臂描述中左右臂的前缀固定为 `left` 和 `right`。

### MoveIt 与 Gazebo（单臂）

`moveit_gazebo.launch.py` 由 `diana_moveit_config` 提供，把单臂 MoveIt 和 Gazebo 仿真一起启动。RViz 打开后，选择对应机型的规划组（例如 `diana7g2_arm`），设置目标并点击 **Plan & Execute**，即可在 Gazebo 中移动机器人：

```bash
ros2 launch diana_moveit_config moveit_gazebo.launch.py robot_type:=diana7g2
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | `diana3` | `diana3`、`diana7` 或 `diana7g2` |
| `use_rviz` | `true` | 是否启动 RViz |
| `gz_args` | `-r empty.sdf` | 转发给 Gazebo 的参数 |

它用 `diana_gazebo_bringup` 的 `urdf/diana.gazebo.urdf.xacro`（`gazebo_effort` 为 `false`）只展开一次机器人描述，并把同一份描述传给 `gazebo_diana_arm_example_controller.launch.py`（控制器为 `<robot_type>_arm_controller`，不启动其 RViz）和 `move_group.launch.py`（`use_sim_time` 为 `true`）。

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-moveit-gazebo.webm" type="video/webm">
</video>
```

上面的录屏是该命令的运行结果：`diana7g2` 的 MoveIt 与 Gazebo 联合仿真。

### MoveIt 与 Gazebo（双臂）

`moveit_duo_gazebo.launch.py` 由 `diana_moveit_config` 提供，把双臂 MoveIt 和 Gazebo 仿真一起启动：

```bash
ros2 launch diana_moveit_config moveit_duo_gazebo.launch.py
```

它的参数为 `robot_config_file`（默认 `diana_duo.config.yaml`）、`use_rviz`（默认 `true`）和 `gz_args`（默认 `-r`）。配置文件中的两台机械臂可以是任意一对受支持的型号（`diana3`、`diana7`、`diana7g2`），`arm_prefixes` 必须为 `['left', 'right']`，`namespace` 必须为空。它用 `diana_duo.gazebo.urdf.xacro`（`gazebo_effort` 为 `false`）展开描述，以 `controller_mode:=trajectory` 包含 `gazebo_diana_duo_example_controller.launch.py`，并包含 `move_group_duo.launch.py`（`use_sim_time` 为 `true`，RViz 配置 `moveit_diana_duo_gazebo.rviz`）。

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-jazzy-moveit-gazebo-duo.webm" type="video/webm">
</video>
```

上面的录屏是 `ros2 launch diana_moveit_config moveit_duo_gazebo.launch.py` 的运行结果。

RViz 打开后，选择对应的规划组，设置目标并点击 **Plan & Execute**，即可在 Gazebo 中移动机器人。

## 控制器配置

### 单臂控制器文件

`diana.gazebo.urdf.xacro` 让 `gz_ros2_control` 插件加载 `config/<robot_type>_gazebo_controllers.yaml`，单臂启动文件的 spawner 也使用同一文件。三个文件以 `/**` 声明，结构相同，控制器管理器更新率为 1000 Hz，声明的控制器如下（示例控制器类型均取自 [diana_example_controllers](diana_example_controllers.md)）：

| 控制器名 | 类型 |
| --- | --- |
| `<robot_type>_arm_controller` | `joint_trajectory_controller/JointTrajectoryController` |
| `joint_position_example_controller` | `diana_example_controllers/JointPositionExampleController` |
| `joint_velocity_example_controller` | `diana_example_controllers/JointVelocityExampleController` |
| `joint_impedance_example_controller` | `diana_example_controllers/JointImpedanceExampleController` |
| `joint_state_broadcaster` | `joint_state_broadcaster/JointStateBroadcaster` |
| `gravity_compensation_example_controller` | `diana_example_controllers/GravityCompensationExampleController` |
| `model_example_controller` | `diana_example_controllers/ModelExampleController` |
| `cartesian_impedance_example_controller` | `diana_example_controllers/CartesianImpedanceExampleController` |

各示例控制器的参数 `robot_type` 设为对应机型；`joint_position_example_controller` 和 `joint_velocity_example_controller` 的参数 `gazebo` 设为 `true`；`model_example_controller`、`gravity_compensation_example_controller` 和 `cartesian_impedance_example_controller` 的 `arm_prefix` 为空。`<robot_type>_arm_controller` 使用 `position` 命令接口和 `position`、`velocity` 状态接口，关节为 `<robot_type>_joint1` 至 `<robot_type>_joint7`。`joint_impedance_example_controller` 的增益按机型不同：

| 机型 | `k_gains` | `d_gains` |
| --- | --- | --- |
| `diana3` | `24.0, 24.0, 24.0, 24.0, 10.0, 6.0, 2.0` | `2.0, 2.0, 2.0, 1.0, 1.0, 1.0, 0.5` |
| `diana7`、`diana7g2` | `48.0, 48.0, 48.0, 48.0, 20.0, 16.0, 12.0` | `4.0, 4.0, 4.0, 2.0, 2.0, 2.0, 1.5` |

### 双臂控制器文件

双臂描述让 `gz_ros2_control` 插件加载 `config/controllers.yaml`，双臂启动文件中 `joint_state_broadcaster` 的 spawner 也使用它。该文件的 `controller_manager` 更新率为 1000 Hz，声明了 `joint_state_broadcaster`、`diana_robot_state_broadcaster`、`diana_duo_joint_impedance_example_controller` 以及 `move_to_start_example_controller`、`joint_position_example_controller`、`joint_velocity_example_controller`、`joint_impedance_example_controller`、`gravity_compensation_example_controller`、`model_example_controller`、`cartesian_impedance_example_controller` 的类型。其中 `diana_duo_joint_impedance_example_controller` 的参数为 `update_rate: 1000`、`robot_types: ['diana3', 'diana3']`、`arm_prefixes: ['left', 'right']` 和一组 `k_gains`、`d_gains`，`impedance` 模式下启动文件会按实际机型覆盖 `robot_types` 和增益。

`config/duo_trajectory_controllers.yaml` 为三种机型分别定义 `left_<robot_type>_arm_controller` 和 `right_<robot_type>_arm_controller`，类型为 `joint_trajectory_controller/JointTrajectoryController`，使用 `position` 命令接口和 `position`、`velocity` 状态接口，关节为 `<left|right>_<robot_type>_joint1` 至 `_joint7`。

## `diana_gazebo_hardware`

`diana_gazebo_hardware` 是一个 `gz_ros2_control` 系统插件，类名 `diana_gazebo_hardware/DianaGazeboHardwareInterface`（基类 `gz_ros2_control::GazeboSimSystemInterface`，库 `diana_gz_hardware_plugins`，当前版本 `3.5.3`）。它通过 pluginlib 加载并包装标准的 `gz_ros2_control/GazeboSimSystem`，把所有关节和传感器逻辑转发给它，并在此基础上增加：

- **重力补偿**：用 `pinocchio` 根据 URDF 构建重力模型，在 `write()` 中把重力力矩叠加到力矩（`effort`）命令上，使力矩控制的关节在仿真中保持重力补偿。
- **模型和状态接口**：导出 `<prefix><robot_type>` 下的 `robot_model` 与 `robot_state` 状态接口，使依赖模型的控制器（如 `model_example_controller`）能在仿真中激活。模型是由 `diana_description` 的 `robots/<robot_type>/<robot_type>.urdf.xacro` 生成不带前缀的 URDF，再离线构建的 libfranka for diana `franka::Model`；`robot_state` 是根据仿真关节位置和速度合成的 `franka::RobotState`。
- **TCP 力/力矩接口**：导出 `<prefix><robot_type>_tcp` 的六个状态接口 `force.x`、`force.y`、`force.z`、`torque.x`、`torque.y`、`torque.z`，数据来自由测量力矩残差估计的外部力。
- **笛卡尔位姿接口**：导出 16 个 `<prefix><i>/cartesian_pose_state` 状态接口（列主序 4x4 的 `O_T_EE`）。

命令接口原样来自被包装的系统。只有在能为 `robot_type` 构建单臂 `franka::Model` 时才导出模型、状态、力/力矩和位姿接口；双臂描述的 `robot_type` 为 `diana_duo`，此时插件只提供重力补偿和透传。

`diana.gazebo.urdf.xacro` 和双臂描述在 `gazebo_effort` 为 `true`（两个示例控制器启动文件的默认值）时使用此插件，否则使用 `gz_ros2_control/GazeboSimSystem`。
