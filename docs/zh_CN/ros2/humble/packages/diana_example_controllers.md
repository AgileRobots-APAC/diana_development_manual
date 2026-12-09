# 示例控制器

软件包名称：`diana_example_controllers`

`diana_example_controllers` 是一组基于 `ros2_control` 的示例控制器插件，演示如何在 Diana 硬件接口上实现关节力矩、关节位置/速度、笛卡尔位姿/速度和肘部控制，以及如何读取机器人模型。它们是学习和参考用的示例，不是面向生产的控制器。

## 安装

请参阅 [开发准备](../development.md)。源码仓库为 [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git)（分支 `humble`），本包位于其中的 `diana_example_controllers/` 目录。

## 软件包概述

该包（版本 `2.7.0`）编译为一个控制器插件库 `diana_example_controllers`，插件类型登记在 `diana_example_controllers.xml` 中，基类为 `controller_interface::ControllerInterface`，共 12 个插件类。所有控制器的源码都直接位于 `src/` 下（头文件位于 `include/diana_example_controllers/`），另有 `motion_generator.cpp`（起始位姿示例使用的关节轨迹生成器）和两个辅助头文件：`robot_utils.hpp`（从 `robot_description` 解析机器人名称）与 `default_robot_behavior_utils.hpp`（默认碰撞阈值和 `set_default_behavior` 服务调用）。

控制器名称与类型的对应关系和增益参数由 [diana_bringup](diana_bringup.md) 的 `config/controllers.yaml` 提供：控制器管理器的 `update_rate` 为 `1000`（Hz），`thread_priority` 为 `98`。

示例控制器通过 [diana_semantic_components](diana_semantic_components.md) 访问笛卡尔位姿、笛卡尔速度和机器人模型接口，通过 `ros2_control` 自带的 `semantic_components::ForceTorqueSensor` 读取力/力矩接口，通过 [diana_msgs](diana_msgs.md) 和 `std_srvs` 调用 [diana_hardware](diana_hardware.md) 的服务。`package.xml` 声明的依赖为 `controller_interface`、`diana_msgs`、`diana_semantic_components`、`pinocchio`、`pluginlib`、`rclcpp`、`rclcpp_lifecycle`、`sensor_msgs`、`std_srvs` 和 `eigen`；`CMakeLists.txt` 还查找 `moveit_core` 和 `moveit_msgs`，关节阻抗 IK 示例通过它们调用 MoveIt 的逆解服务。

包中只有控制器插件，没有可执行节点。测试（`test/`）会逐个加载 `diana_example_controllers.xml` 中登记的全部插件，并单独测试重力补偿和起始位姿示例。

## 启动示例控制器

### 单臂示例

示例通过 [diana_bringup](diana_bringup.md) 的 `example.launch.py` 启动。该启动文件从机器人配置文件读取机型和 IP（默认读取 `diana_bringup/config/diana.config.yaml`），为配置文件中的每台机器人包含一次 `diana.launch.py`，启动 `robot_state_publisher`、`ros2_control_node`、`joint_state_broadcaster`、`diana_robot_state_broadcaster`（仅在 `use_fake_hardware` 不为 `"true"` 时）等基础节点，再用 `spawner` 加载 `controller_names` 指定的控制器。

| 启动参数 | 默认值 | 说明 |
|---|---|---|
| `controller_names` | 无（必填） | 要加载的控制器名称，多个名称用逗号分隔，每个名称对应配置文件中的一台机器人 |
| `robot_config_file` | `diana_bringup/config/diana.config.yaml` | 机器人配置文件的路径 |
| `robot_ips` | 空 | 可选，逗号分隔的 IP 列表，非空时覆盖配置文件中的 `robot_ip` |

机型 `robot_type`（`diana3`、`diana7` 或 `diana7g2`）、`robot_ip`、`namespace` 和 `use_fake_hardware` 都来自配置文件。默认文件中 `robot_type` 为 `"diana3"`、`robot_ip` 为 `"192.168.10.75"`、`namespace` 为 `"NS_1"`、`use_fake_hardware` 为 `"false"`（即连接真实机器人），运行前请改成自己的值：

```bash
ros2 launch diana_bringup example.launch.py controller_names:=gravity_compensation_example_controller
```

`controller_names` 中的名称包含 `controller` 时，启动文件用 `spawner`（参数文件为 `controllers.yaml`，`--controller-manager-timeout 30`）加载它，因此必须是 `controllers.yaml` 中定义过的控制器名称；不包含 `controller` 的名称会被当作 `diana_example_controllers` 包中的可执行节点启动，而本包没有可执行节点。

`diana.launch.py` 把 `robot_type` 和 `arm_prefix` 作为参数传给 `ros2_control_node`，示例控制器从中读取这些参数。命名空间和多机器人用法见 [diana_bringup](diana_bringup.md)。

### 关节阻抗 IK 示例

`joint_impedance_with_ik_example_controller` 需要 MoveIt 的 `compute_ik` 服务，该服务由 [diana_moveit_config](diana_moveit_config.md) 的 `move_group` 提供。为此 [diana_bringup](diana_bringup.md) 提供了专用的启动文件 `joint_impedance_with_ik_example_controller.launch.py`：它以 `controller_names:=joint_impedance_with_ik_example_controller` 包含 `example.launch.py`，并为配置文件中的每台机器人包含 `diana_moveit_config` 的 `move_group.launch.py`。唯一的启动参数是 `robot_config_file`（默认 `diana_bringup/config/diana.config.yaml`）：

```bash
ros2 launch diana_bringup joint_impedance_with_ik_example_controller.launch.py
```

控制器本身的接口、参数和前提见下文对应的小节。

## 接口与参数约定

各示例控制器共用下面的约定。

**接口名称。** 记 `<名称>` 为 `<arm_prefix>_<robot_type>`（`arm_prefix` 为空时只有 `<robot_type>`，例如 `diana3`）。关节接口为 `<名称>_joint1` 到 `<名称>_joint7` 下的 `position`、`velocity`、`effort`；机器人时间接口为 `<名称>/robot_time`；机器人模型接口为 `<名称>/robot_model` 和 `<名称>/robot_state`；力/力矩传感器接口为 `<名称>_tcp` 下的 `force.x/y/z`、`torque.x/y/z`。笛卡尔位姿、笛卡尔速度和肘部接口来自语义组件，`arm_prefix` 非空时在最前面加 `<arm_prefix>_`。示例控制器都按 7 个关节编写。

**通用参数。** 所有示例都声明 `arm_prefix`（字符串，默认空）。重力补偿、关节阻抗、模型和起始位姿示例直接读取 `robot_type` 参数；关节位置/速度、笛卡尔、肘部示例在配置阶段通过 `robot_state_publisher` 的参数服务取得 `robot_description`，用其中 `<robot>` 元素的 `name` 属性作为机器人名称（`diana_bringup` 的 URDF 中它等于 `robot_type`）；关节阻抗 IK 示例两者都用。代码只在起始位姿示例中检查机型，在模型示例中检查 `robot_type` 与 `robot_description` 是否一致。

**默认碰撞行为与默认行为。** 关节速度、笛卡尔位姿/速度/姿态、肘部示例在配置阶段调用 `service_server/set_full_collision_behavior`（类型 `diana_msgs/srv/SetFullCollisionBehavior`），把碰撞阈值设为代码中的默认值：关节力矩下阈值（标称和加速度）`25, 25, 22, 20, 19, 17, 14` Nm，上阈值 `35, 35, 32, 30, 29, 27, 24` Nm；笛卡尔下阈值 `30, 30, 30, 25, 25, 25`，上阈值 `40, 40, 40, 35, 35, 35`（力 N、力矩 Nm）。这些控制器以及关节位置示例还调用 `service_server/set_default_behavior`（类型 `std_srvs/srv/Trigger`），让硬件为所连接的机型设置默认的关节和笛卡尔阻抗；该服务 5 秒内不可用、5 秒内无响应或返回 `success: false` 时配置失败。关节阻抗 IK 示例只调用碰撞行为服务。这些服务由真实的 `diana_hardware` 提供；关节位置/速度示例的参数 `gazebo` 为 `true` 时跳过这些调用。服务名称是相对名称，配置文件的 `namespace` 不为空时位于该命名空间下。

```{warning}
除 `model_example_controller` 之外，这些控制器都会向机器人发送力矩、速度或位置指令，机械臂会真实运动。运行前请确认工作空间内无人员和障碍物、急停可随时触及、机器人处于允许外部控制的状态，并先阅读[安全边界](../../../reference/safety.md)；FCI 与网络前提见 [FCI 概览](../../../fci/overview.md)。首次运行请保持保守姿态，随时准备按下急停。
```

```{note}
按 `example.launch.py` 文件头注释，肘部和笛卡尔类示例会调用服务（例如 `set_full_collision_behavior`）并使用 `robot_time`、`elbow_state` 等接口，这些只由真实的 `diana_hardware` 提供，需要 `use_fake_hardware` 为 `"false"` 且机器人可达；使用 `mock_components/GenericSystem` 模拟硬件时，注释建议使用关节层面的示例（`gravity_compensation_example_controller`、`joint_impedance_example_controller`）。
```

## 控制器列表

下表汇总 `controllers.yaml` 中登记的示例，各控制器的详细说明见下面的小节。“额外前提”一栏列出除关节接口之外代码依赖的东西，这些由真实的 `diana_hardware`（或 MoveIt）提供。

| 示例控制器 | 说明 | 命令接口 | 额外前提 |
|---|---|---|---|
| <a href="#gravity-compensation-example-controller"><code>gravity_compensation_example_controller</code></a> | 零力矩重力补偿，打印外部力估计 | 关节 `effort` | TCP 力/力矩状态接口 |
| <a href="#joint-impedance-example-controller"><code>joint_impedance_example_controller</code></a> | 关节阻抗律，关节 4、5 周期运动 | 关节 `effort` | 无 |
| <a href="#joint-impedance-with-ik-example-controller"><code>joint_impedance_with_ik_example_controller</code></a> | MoveIt 逆解 + 关节阻抗律，末端画圆弧 | 关节 `effort` | `compute_ik`、碰撞行为服务、模型、位姿和 `robot_time` 接口 |
| <a href="#joint-position-example-controller"><code>joint_position_example_controller</code></a> | 关节位置指令，周期偏移 | 关节 `position` | 默认行为服务、`robot_time` |
| <a href="#joint-velocity-example-controller"><code>joint_velocity_example_controller</code></a> | 关节速度指令，关节 4、5 往复 | 关节 `velocity` | 碰撞行为和默认行为服务 |
| <a href="#cartesian-velocity-example-controller"><code>cartesian_velocity_example_controller</code></a> | 笛卡尔速度指令，x、z 方向往复 | 笛卡尔速度 | 碰撞行为和默认行为服务 |
| <a href="#cartesian-pose-example-controller"><code>cartesian_pose_example_controller</code></a> | 笛卡尔位姿指令，x、z 平面圆弧 | 笛卡尔位姿 | 碰撞行为和默认行为服务、位姿状态、`robot_time` |
| <a href="#cartesian-orientation-example-controller"><code>cartesian_orientation_example_controller</code></a> | 笛卡尔位姿指令，姿态绕 x 轴周期转动 | 笛卡尔位姿 | 碰撞行为和默认行为服务、位姿状态、`robot_time` |
| <a href="#cartesian-elbow-example-controller"><code>cartesian_elbow_example_controller</code></a> | 保持末端位姿，肘部周期变化（另有同类型的 `cartesian_pose_elbow_example_controller`） | 笛卡尔位姿 + 肘部 | 碰撞行为和默认行为服务、位姿和肘部状态、`robot_time` |
| <a href="#elbow-example-controller"><code>elbow_example_controller</code></a> | 速度模式下只活动肘部 | 笛卡尔速度 + 肘部 | 碰撞行为和默认行为服务、肘部状态、`robot_time` |
| <a href="#model-example-controller"><code>model_example_controller</code></a> | 只读取并打印机器人模型 | 无 | 机器人模型接口 |
| <a href="#move-to-start-example-controller"><code>move_to_start_example_controller</code></a> | 平滑移动到起始关节配置 | 关节 `effort` | 无 |

`controllers.yaml` 中还登记了 `gripper_example_controller`（类型 `diana_example_controllers/GripperExampleController`），不支持：本包没有该类型，加载会失败，见[夹爪不受支持](../../overview.md)。

### `gravity_compensation_example_controller`

类型 `diana_example_controllers/GravityCompensationExampleController`。只向 7 个关节的 `effort` 接口写零力矩，让机器人由内部重力补偿悬停（机械臂可被手推动），并每 100 个控制周期打印一次刚度坐标系下的外部力和力矩估计。

- 命令接口：`<名称>_joint1` 到 `<名称>_joint7` 的 `effort`。
- 状态接口：`<名称>_tcp` 的力/力矩传感器接口（`force.x/y/z`、`torque.x/y/z`）。这些接口在 `diana_hardware` 的 xacro 中声明，模拟硬件同样提供。
- 参数：`robot_type`（默认 `diana3`）、`arm_prefix`（默认空）。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=gravity_compensation_example_controller
```

```{warning}
机械臂处于零力矩模式，不会主动保持位置，受力后会随之移动。请先支撑好机械臂和末端负载，并保持手在急停可达范围内。
```

### `joint_impedance_example_controller`

类型 `diana_example_controllers/JointImpedanceExampleController`。用关节阻抗律（速度经一阶滤波）输出力矩，使关节 4 和关节 5 以最大 π/4 rad 的偏移、5 秒的周期缓慢往复运动（两者方向相反），其余关节保持激活时的初始位置，整体较为柔顺。

- 命令接口：7 个关节的 `effort`。
- 状态接口：7 个关节的 `position` 和 `velocity`。
- 参数：`robot_type`（默认空）、`arm_prefix`、`k_gains`、`d_gains`（各 7 个值，必须设置，为空或长度不对时配置失败）。`controllers.yaml` 中 `k_gains` 为 `50, 50, 50, 50, 20, 10, 5`，`d_gains` 为 `4, 4, 4, 2, 2, 2, 1`。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=joint_impedance_example_controller
```

```{warning}
该控制器输出力矩并使机械臂运动，请确认关节 4、5 的运动范围内没有障碍物。
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-impedance-real-robot.webm" type="video/webm">
</video>
```

上面的录屏是在真实机械臂上运行 `joint_impedance_example_controller` 时 RViz 中显示的机器人状态。

### `joint_impedance_with_ik_example_controller`

类型 `diana_example_controllers/JointImpedanceWithIKExampleController`。让末端位置在 x、z 平面内沿半径 0.1 m 的圆弧小幅运动（角度 `π/16 · (1 − cos(π/5 · t))`，周期 10 秒，姿态保持初始值），每个周期通过 MoveIt 的 `compute_ik` 服务（OrocosKDL LMA）求逆解，再用关节阻抗律加科氏力补偿输出力矩。逆解请求的规划组为 `<名称>_arm`，参考坐标系为 `<名称>_link0`。

- 命令接口：7 个关节的 `effort`。
- 状态接口：16 个位姿状态、7 个关节的 `position`、`velocity`、`effort`，`robot_model`、`robot_state` 和 `robot_time`。
- 参数：`robot_type`（默认 `diana3`）、`arm_prefix`、`k_gains`、`d_gains`（各 7 个值，必须设置）。`controllers.yaml` 中 `k_gains` 为 `600, 600, 600, 600, 250, 150, 50`，`d_gains` 为 `30, 30, 30, 30, 10, 10, 5`。
- 代码还读取继承自 franka_ros2 的遗留参数 `load_gripper`，它只能为 `false`（不支持 `true`），见[夹爪不受支持](../../overview.md)。
- 配置阶段最多等待 10 秒，直到 `compute_ik` 和 `service_server/set_full_collision_behavior` 都可用，否则配置失败。

使用专门的启动文件（会同时启动 MoveIt）：

```bash
ros2 launch diana_bringup joint_impedance_with_ik_example_controller.launch.py
```

```{warning}
该控制器输出力矩并使机械臂在笛卡尔空间内运动，需要真实硬件和可用的 `compute_ik` 服务。
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-impedance-with-ik-real-robot.webm" type="video/webm">
</video>
```

上面的录屏是在真实的 `diana3` 上运行 `joint_impedance_with_ik_example_controller.launch.py` 的效果。

### `joint_position_example_controller`

类型 `diana_example_controllers/JointPositionExampleController`。向 7 个关节的 `position` 接口写位置指令：在第一个控制周期读取的初始位置上叠加偏移 `π/16 · (1 − cos(π/5 · t)) · 0.2`（最大约 0.079 rad，周期 10 秒），关节 4、5 与其余关节的偏移方向相反。

- 命令接口：7 个关节的 `position`。
- 状态接口：7 个关节的 `position`，以及 `robot_time`（`gazebo` 为 `false` 时）。
- 参数：`arm_prefix`、`gazebo`（默认 `false`）。`gazebo` 为 `true` 时不申请 `robot_time`，按固定步长累计时间，并跳过默认行为服务调用。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=joint_position_example_controller
```

```{warning}
该控制器让所有关节同时运动，请确认整个工作空间无障碍物。
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-position-example.webm" type="video/webm">
</video>
```

上面的录屏是运行 `ros2 launch diana_bringup example.launch.py controller_names:=joint_position_example_controller` 的结果。

### `joint_velocity_example_controller`

类型 `diana_example_controllers/JointVelocityExampleController`。向 7 个关节的 `velocity` 接口写速度指令：关节 4 和关节 5 以相反方向运动，角速度按 `0.05 · (1 − cos(2π/8 · t))` 变化（最大 0.1 rad/s，周期 8 秒），每 8 秒换一次方向；其余关节速度为零。

- 命令接口：7 个关节的 `velocity`。
- 状态接口：7 个关节的 `position` 和 `velocity`。
- 参数：`arm_prefix`、`gazebo`（默认 `false`）。`gazebo` 为 `true` 时跳过碰撞行为和默认行为服务调用。`robot_description` 为空时配置失败。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=joint_velocity_example_controller
```

```{warning}
该控制器通过速度接口让机械臂运动，请确认关节 4、5 的运动范围内没有障碍物。
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-joint-velocity-example.webm" type="video/webm">
</video>
```

上面的录屏是运行 `ros2 launch diana_bringup example.launch.py controller_names:=joint_velocity_example_controller` 的结果。

### `cartesian_velocity_example_controller`

类型 `diana_example_controllers/CartesianVelocityExampleController`。通过笛卡尔速度接口给出 x 和 z 方向的线速度（方向角 π/4，速度按 `0.025 · (1 − cos(2π/4 · t))` 变化，最大 0.05 m/s，每 4 秒换一次方向），角速度为零。

- 命令接口：`vx`、`vy`、`vz`、`wx`、`wy`、`wz` 下的 `cartesian_velocity`（不含肘部）。
- 状态接口：无。
- 参数：`arm_prefix`。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=cartesian_velocity_example_controller
```

```{warning}
末端会在 x、z 方向上往复运动，请确认末端周围有足够净空。
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-velocity-example.webm" type="video/webm">
</video>
```

上面的录屏是运行 `ros2 launch diana_bringup example.launch.py controller_names:=cartesian_velocity_example_controller` 的结果。

### `cartesian_pose_example_controller`

类型 `diana_example_controllers/CartesianPoseExampleController`。通过笛卡尔位姿指令让末端在 x、z 平面内沿半径 0.1 m 的圆弧运动（角度 `π/4 · (1 − cos(π/5 · t))`，最大 π/2，周期 10 秒），姿态保持初始值。时间取自 `robot_time`。

- 命令接口：16 个 `cartesian_pose_command`（不含肘部）。
- 状态接口：16 个 `cartesian_pose_state` 和 `robot_time`。
- 参数：`arm_prefix`。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=cartesian_pose_example_controller
```

```{warning}
末端会在 x、z 方向上各运动约 0.1 m，请确认末端周围有足够净空。
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-pose-example.webm" type="video/webm">
</video>
```

上面的录屏是运行 `ros2 launch diana_bringup example.launch.py controller_names:=cartesian_pose_example_controller` 的结果。

### `cartesian_orientation_example_controller`

类型 `diana_example_controllers/CartesianOrientationExampleController`。通过笛卡尔位姿指令保持末端位置不变，使末端姿态绕基坐标系 x 轴转动，角度为 `π/8 · (1 − cos(π/5 · t))`（最大 π/4 rad，周期 10 秒）。

- 命令接口：16 个 `cartesian_pose_command`。
- 状态接口：16 个 `cartesian_pose_state` 和 `robot_time`。
- 参数：`arm_prefix`。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=cartesian_orientation_example_controller
```

```{warning}
末端姿态会发生明显转动，请确认末端工具和线缆周围有足够空间。
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-cartesian-orientation-example.webm" type="video/webm">
</video>
```

上面的录屏是运行 `ros2 launch diana_bringup example.launch.py controller_names:=cartesian_orientation_example_controller` 的结果。

### `cartesian_elbow_example_controller`

类型 `diana_example_controllers/CartesianElbowExampleController`。通过笛卡尔位姿加肘部指令保持末端位姿为初始值，同时让肘部的 `joint_3_position` 在初始值上增加 `π/15 · (1 − cos(π/5 · t))`（最大 2π/15 rad，周期 10 秒），`joint_4_sign` 保持不变，即只活动零空间。

`controllers.yaml` 中 `cartesian_elbow_example_controller` 和 `cartesian_pose_elbow_example_controller` 两个名称都使用这个类型，行为相同，选其一启动即可。

- 命令接口：16 个 `cartesian_pose_command` 和 2 个 `elbow_command`。
- 状态接口：16 个 `cartesian_pose_state`、2 个 `elbow_state` 和 `robot_time`。
- 参数：`arm_prefix`。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=cartesian_elbow_example_controller
```

```{warning}
肘部会明显摆动，请确认肘部周围有足够空间。该控制器需要真实硬件的肘部指令接口。
```

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../../_static/videos/ros2-humble-elbow-example.webm" type="video/webm">
</video>
```

上面的录屏是运行 `ros2 launch diana_bringup example.launch.py controller_names:=cartesian_elbow_example_controller` 和 `ros2 launch diana_bringup example.launch.py controller_names:=elbow_example_controller` 的结果，两者的效果比较接近，只录了一段。

### `elbow_example_controller`

类型 `diana_example_controllers/ElbowExampleController`。通过笛卡尔速度接口给出零线速度和零角速度，同时让肘部做与 `cartesian_elbow_example_controller` 相同的周期变化，即用速度模式活动零空间。

- 命令接口：6 个 `cartesian_velocity` 和 2 个 `elbow_command`。
- 状态接口：2 个 `elbow_state` 和 `robot_time`。
- 参数：`arm_prefix`。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=elbow_example_controller
```

```{warning}
肘部会明显摆动，请确认肘部周围有足够空间。该控制器需要真实硬件的肘部指令接口。
```

`elbow_example_controller` 的运行效果与上一节的 `cartesian_elbow_example_controller` 比较接近，录屏见上一节。

### `model_example_controller`

类型 `diana_example_controllers/ModelExampleController`。不发送任何指令，只通过 `DianaRobotModel` 读取机器人模型，每秒最多打印一次质量矩阵、科氏力向量、重力向量、关节 4 的位姿、关节 4 坐标系下关节 4 的本体雅可比，以及基坐标系下末端的雅可比。

- 命令接口：无。
- 状态接口：`<名称>/robot_model` 和 `<名称>/robot_state`。
- 参数：`robot_type`、`arm_prefix`（默认均为空）。`robot_type` 为空时从 `robot_description` 解析；不为空且与 `robot_description` 中的名称不一致时配置失败；两者都得不到时配置失败。

```bash
ros2 launch diana_bringup example.launch.py controller_names:=model_example_controller
```

### `move_to_start_example_controller`

类型 `diana_example_controllers/MoveToStartExampleController`。用关节阻抗律输出力矩，沿 `MotionGenerator` 生成的同步轨迹（速度和加速度上限取默认值的 0.2 倍）把机械臂平滑移动到起始关节配置。轨迹结束后继续以阻抗律保持在目标位置，并把参数 `process_finished` 设为 `true`。

- 命令接口：7 个关节的 `effort`。
- 状态接口：7 个关节的 `position` 和 `velocity`。
- 参数：`robot_type`（默认空）、`arm_prefix`、`k_gains`、`d_gains`（各 7 个值，必须设置）、`start_joint_configuration`（默认空，空时使用机型默认值；非空时必须为 7 个值）、`process_finished`（默认 `false`）。`controllers.yaml` 中 `k_gains` 为 `600, 600, 600, 600, 250, 150, 50`，`d_gains` 为 `30, 30, 30, 20, 10, 10, 5`。
- 只支持 `robot_type` 为 `diana3`、`diana7` 或 `diana7g2`，否则配置失败。各机型的默认起始配置如下：

| `robot_type` | 默认起始关节配置（rad） |
|---|---|
| `diana3` | `0, -π/4, 0, 3π/4, 0, π/2, 0` |
| `diana7` | `0, -π/4, 0, 3π/4, 0, -π/2, 0` |
| `diana7g2` | `0, -π/4, 0, 3π/4, 0, π/2, 0` |

```bash
ros2 launch diana_bringup example.launch.py controller_names:=move_to_start_example_controller
```

```{warning}
机械臂会从当前姿态运动到起始姿态，路径上的所有关节都可能大幅运动，请确认全部工作空间无障碍物。
```

## 编写自定义控制器

自定义控制器需要在 `command_interface_configuration()` 和 `state_interface_configuration()` 中列出所需的接口名称。Diana 硬件接口实际提供的接口由 `diana_hardware/ros2_control/diana_arm.ros2_control.xacro`（及其包含的 `diana_ros2_control_macros.xacro`）与硬件接口源码决定（下表中 `arm_prefix` 为 `arm_prefix` 参数加下划线，无前缀时为空）。

| 接口 | 名称 | 说明 |
| --- | --- | --- |
| 关节命令 | `arm_prefix` + `<robot_type>_joint<1..7>` 下的 `position`、`velocity`、`effort` | 关节位置、速度、力矩；`diana_bringup` 的 xacro 默认包含力矩命令 |
| 关节状态 | `arm_prefix` + `<robot_type>_joint<1..7>` 下的 `position`、`velocity`、`effort` | 关节状态 |
| 笛卡尔速度命令 | `vx`、`vy`、`vz`、`wx`、`wy`、`wz`（均带 `arm_prefix`）下的 `cartesian_velocity` | 6 个 GPIO 条目 |
| 笛卡尔位姿命令 | `0` 到 `15`（带 `arm_prefix`）下的 `cartesian_pose_command` | 16 个 GPIO 条目，列主序 4x4 位姿矩阵 |
| 肘部命令 | `joint_3_position`、`joint_4_sign`（带 `arm_prefix`）下的 `elbow_command` | 必须与笛卡尔位姿或速度命令同时占用 |
| 笛卡尔位姿状态 | `0` 到 `15`（带 `arm_prefix`）下的 `cartesian_pose_state` | 当前位姿矩阵 |
| 肘部状态 | `joint_3_position`、`joint_4_sign`（带 `arm_prefix`）下的 `elbow_state` | 当前肘部配置 |
| 机器人状态与模型 | `arm_prefix` + `<robot_type>` 下的 `robot_state`、`robot_model`、`robot_time` | 完整机器人状态、动力学模型句柄和机器人时间 |
| 力/力矩传感器 | `arm_prefix` + `<robot_type>_tcp` 下的 `force.x`、`force.y`、`force.z`、`torque.x`、`torque.y`、`torque.z` | 刚度坐标系下估计的外部力和力矩 |

```{important}
`robot_state`、`robot_model`、`robot_time`、`cartesian_pose_state` 和 `elbow_state` 这些状态接口不在 xacro 中声明，而由 `diana_hardware/DianaHardwareInterface` 在代码中导出，肘部和笛卡尔 GPIO 命令的实际行为也由它实现。模拟硬件（`mock_components/GenericSystem`）只提供 xacro 中声明的关节、GPIO 命令和力/力矩接口，依赖上述状态接口或硬件服务的控制器只能在真实硬件上运行。硬件接口的细节见 [diana_hardware](diana_hardware.md)。
```

```{important}
`robot_state`、`robot_model` 这类句柄型接口不能直接当作普通的 `double` 使用，也不建议自己拼装位姿、肘部和模型接口的名称。请使用 `diana_semantic_components` 提供的语义组件（`DianaRobotState`、`DianaRobotModel`、`DianaCartesianPoseInterface`、`DianaCartesianVelocityInterface`），它们负责生成接口名称并读写这些数据，示例控制器就是这样用的。参见 [diana_semantic_components](diana_semantic_components.md)。机器人状态也可以通过 [diana_robot_state_broadcaster](diana_robot_state_broadcaster.md) 以话题形式获得。
```

编写时可参考示例控制器的做法：

- 在 `on_init()` 中用 `auto_declare` 声明 `arm_prefix` 等参数，在 `on_configure()` 中读取；
- 机器人名称从 `robot_state_publisher` 的 `robot_description` 参数解析（`robot_utils::getRobotNameFromDescription()`），使接口名称与已加载的模型一致；
- 在 `on_activate()` 中用语义组件的 `assign_loaned_*_interfaces()` 绑定接口，在 `on_deactivate()` 中 `release_interfaces()`；
- 需要设置碰撞行为等非实时参数时，在 `on_configure()` 中调用 `service_server/...` 服务（可直接使用 `default_robot_behavior_utils.hpp` 中的 `DefaultRobotBehavior::getDefaultCollisionBehaviorRequest()` 和 `DefaultRobotBehavior::setDefaultBehavior()`）；
- 每类命令接口必须整组申请（7 个关节、6 个笛卡尔速度、16 个位姿或 2 个肘部条目），只申请其中一部分时硬件拒绝切换；同一时刻 `diana_hardware` 只执行一种控制模式，设计控制器时避免多个控制器占用不同模式的命令接口。

```{note}
本包改编自 franka_ros2，其源码带有 Franka Robotics GmbH 的版权声明（Copyright (c) 2023 Franka Robotics GmbH，Apache License 2.0）；改编部分 Copyright (c) 2026 Agile Robots SE。详见[手册概述](/about/overview.md)中的“许可证与第三方声明”。
```
