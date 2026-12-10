# 机器人描述

软件包名称：`diana_description`

## 安装

````{only} ros2_jazzy
请参阅 [Humble 开发准备](humble/development.md) 或 [Jazzy 开发准备](jazzy/development.md)。`diana_description` 不在 `diana_ros2` 主源码中，按开发准备中的步骤用 `vcs import` 导入 `dependency.repos` 时会一并获取。
````

````{only} not ros2_jazzy
请参阅 [Humble 开发准备](humble/development.md)。`diana_description` 不在 `diana_ros2` 主源码中，按开发准备中的步骤用 `vcs import` 导入 `dependency.repos` 时会一并获取。
````

## 软件包概述

`diana_description` 提供 Diana 机械臂的三维模型和机器人参数，用于可视化、仿真以及生成机器人的 URDF 和 SRDF。它只包含描述类内容：xacro、网格、yaml 参数、launch 文件和 RViz 配置。

````{only} ros2_jazzy
`diana_description` 是独立的外部软件包（[diana_description](https://github.com/AgileRobots-APAC/diana_description.git)），不随 `diana_ros2` 源码（[diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git)）提供。`humble` 分支通过源码根目录的 `dependency.repos` 导入 tag `0.2.3`，`jazzy` 分支导入 tag `0.2.1`，许可证为 Apache License 2.0。0.2.3 相对 0.2.1 只更新了 diana3 和 diana7g2 的惯性参数，并在 Duo 的 SRDF 中增加了一条碰撞检查例外，本页内容对两个版本都适用。两个发行版共用这一份描述，仅少数地方有差别，已在文中分别标明。
````

````{only} not ros2_jazzy
`diana_description` 是独立的外部软件包（[diana_description](https://github.com/AgileRobots-APAC/diana_description.git)），不随 `diana_ros2` 源码（[diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git)）提供。`humble` 分支通过源码根目录的 `dependency.repos` 导入这个包（tag `0.2.3`），本页内容对应这个版本，许可证为 Apache License 2.0。
````

````{only} ros2_jazzy
`diana_bringup`、`diana_moveit_config`、`diana_gazebo_bringup`（以及 Jazzy 中的 `diana_selfcollision`）都通过这个软件包获取机器人模型，详见本页“被其他软件包使用”一节。
````

````{only} not ros2_jazzy
`diana_bringup`、`diana_moveit_config` 和 `diana_gazebo_bringup` 都通过这个软件包获取机器人模型，详见本页“被其他软件包使用”一节。
````

## 支持的机型

| `robot_type` | 说明 | 目录 |
| --- | --- | --- |
| `diana3` | Diana3 | `robots/diana3/` |
| `diana7` | Diana7 | `robots/diana7/` |
| `diana7g2` | Diana7G2 | `robots/diana7g2/` |
| `diana3_duo`、`diana7_duo`、`diana7g2_duo` | Diana Duo：两条机械臂装在同一个双臂安装座上，每种机型一个目录 | `robots/<机型>_duo/` |

````{only} ros2_jazzy
三个单臂机型都是 7 个旋转关节（`joint1` 至 `joint7`）。`robot_type` 要与现场机械臂一致，所有命令都需要显式传入。Diana Duo 的入口可以直接用 xacro 展开；`diana_ros2` 的 Jazzy 分支有对应的启动文件和控制配置，Humble 分支没有。
````

````{only} not ros2_jazzy
三个单臂机型都是 7 个旋转关节（`joint1` 至 `joint7`）。`robot_type` 要与现场机械臂一致，所有命令都需要显式传入。Diana Duo 的入口可以直接用 xacro 展开，但 `diana_ros2` Humble 没有对应的启动文件和控制配置。
````

## 软件包内容

::::{list-table}
:header-rows: 1
:widths: 26 74

* - 目录
  - 内容
* - `robots/<机型>/`
  - 单臂机型的入口 xacro（`<机型>.urdf.xacro`、`<机型>.srdf.xacro`）和下表中的 yaml 参数文件
* - `robots/<机型>_duo/`
  - Diana Duo 的入口 xacro（`<机型>_duo.urdf.xacro`、`<机型>_duo.srdf.xacro`）
* - `robots/common/`
  - 各机型共用的 xacro 宏：
    - `diana_arm.xacro`：机械臂的连杆、关节和自碰撞胶囊体
    - `diana_robot.xacro`：在机械臂上加入末端执行器和 Gazebo 传动
    - `diana_duo.xacro`：在双臂安装座上放置两条机械臂
    - `diana_arm.srdf.xacro`、`group_definition.xacro`：SRDF 的规划组、预设姿态和禁用碰撞的连杆对
    - `utils.xacro`：惯量、限位、动力学、运动学等辅助宏
* - `accessories/`
  - Diana Duo 的附件：
    - `diana_duo_mount/`：双臂安装座的 xacro、惯量（`inertials.yaml`）和两条机械臂的安装位姿（`kinematics.yaml`）
    - `diana_head/`：头部的 xacro、惯量和安装位姿
* - `end_effectors/`
  - 末端执行器的通用 xacro 宏（`common/`）；当前版本不包含具体末端执行器的参数
* - `meshes/`
  - 三维模型：`robots/<机型>/visual/`（`.dae`）、`robots/<机型>/collision/`（`.stl`），以及 `accessories/diana_duo_mount/`、`accessories/diana_head/`
* - `launch/`
  - `visualize_diana.launch.py`
* - `rviz/`
  - `visualize_diana.rviz`
* - `scripts/`
  - 在 Docker 中生成 URDF（`create_urdf.sh`、`create_urdf.py`）与启动可视化（`visualize_diana.sh`）的辅助脚本
* - `test/`
  - `urdf_tests.py`：检查三个单臂机型的 URDF 能否正确展开
::::

构建时安装到 `share/diana_description/` 的是 `accessories/`、`end_effectors/`、`launch/`、`meshes/`、`robots/` 和 `rviz/`；`scripts/` 和 `test/` 只在源码目录中使用。

### 机型参数文件

| 文件 | 内容 |
| --- | --- |
| `joint_limits.yaml` | 每个关节的位置（`lower`、`upper`）、速度（`velocity`）和力矩（`effort`）限位，以及基于位置的速度限制（`velocity_offset`、`deceleration_limit`） |
| `kinematics.yaml` | 每个关节相对上一个坐标系的位置（`x`、`y`、`z`）和姿态（`roll`、`pitch`、`yaw`） |
| `dynamics.yaml` | 每个关节的动力学参数（`D`、`K`、`damping`、`friction`、`mu_coulomb`、`mu_viscous`、`motor_inertia`、`gear_ratio`） |
| `inertials.yaml` | 每个连杆的质量、质心和惯量 |
| `collision_capsule.yaml` | 每个连杆的自碰撞胶囊体（位置 `xyz`、方向 `direction`、长度 `length`、半径 `radius`） |
| `accelerometers.yaml` | 加速度计配置；三个机型当前均为 `none`，即不生成加速度计坐标系 |

### 连杆与关节命名

单臂的连杆命名为 `<前缀>link0` 至 `link8`，关节为 `<前缀>joint1` 至 `joint7`（旋转关节）和固定的 `joint8`。前缀为 `<arm_prefix>_<robot_type>_`：不指定 `arm_prefix` 时为 `<robot_type>_`，例如 `diana3_joint1`；`arm_prefix:=left` 时为 `left_diana7_joint1`；`no_prefix:=true` 时没有前缀。`link0` 通过固定关节 `<前缀>base_joint` 连接到 `base` 连杆；`with_sc:=true` 时每个连杆另有 `<连杆名>_sc` 子连杆。

Diana Duo 中，双臂安装座的连杆为 `diana_duo_mount_mounting_point`、`diana_duo_mount_origin`、`diana_duo_mount_<arm_prefix>`（默认 `left`、`right`），头部为 `head_link` 和 `head_camera_mounting_point`。每条机械臂先接到 `<arm_prefix>_base`，其后的连杆和关节按上面的规则命名，例如 `left_diana7_joint1`、`right_diana7_link8`。

## 在 RViz 中可视化

````{only} ros2_jazzy
可视化只加载模型，不连接机械臂，也不会让机械臂运动。先按开发准备（[Humble](humble/development.md)、[Jazzy](jazzy/development.md)）构建并加载包含 `diana_description` 的工作空间；`diana_description` 依赖 `xacro`、`rviz2` 和 `joint_state_publisher_gui`。
````

````{only} not ros2_jazzy
可视化只加载模型，不连接机械臂，也不会让机械臂运动。先按[开发准备](humble/development.md)构建并加载包含 `diana_description` 的工作空间；`diana_description` 依赖 `xacro`、`rviz2` 和 `joint_state_publisher_gui`。
````

```bash
ros2 launch diana_description visualize_diana.launch.py robot_type:=diana3
```

该启动文件以 `hand:=false`、`ee_id:=none` 展开 `robots/<robot_type>/<robot_type>.urdf.xacro`，启动 `robot_state_publisher`、`joint_state_publisher_gui` 和 RViz（配置 `rviz/visualize_diana.rviz`，固定坐标系为 `base`）。在 `joint_state_publisher_gui` 的滑块里拖动关节，可以在 RViz 中查看对应的姿态。

| 启动参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | `diana3` | 机型，即 `robots/` 下的目录名：`diana3`、`diana7`、`diana7g2`；传入 `diana7_duo` 等 Duo 目录名时展开对应的 Diana Duo 入口。请显式传入并与现场机械臂保持一致 |

### 各机型的显示效果

下面是六个机型用上述命令在 RViz 中的显示。右侧的 `joint_state_publisher_gui` 窗口用来拖动关节，Duo 机型的窗口里先列出 `left_` 关节，再列出 `right_` 关节。

```{figure} ../../_static/images/ros2-description-diana3.png
:alt: `diana3` 在 RViz 中的显示
:width: 100%

`diana3`（`robot_type:=diana3`）
```

```{figure} ../../_static/images/ros2-description-diana7.png
:alt: `diana7` 在 RViz 中的显示
:width: 100%

`diana7`（`robot_type:=diana7`）
```

```{figure} ../../_static/images/ros2-description-diana7g2.png
:alt: `diana7g2` 在 RViz 中的显示
:width: 100%

`diana7g2`（`robot_type:=diana7g2`）
```

```{figure} ../../_static/images/ros2-description-diana3_duo.png
:alt: `diana3_duo` 在 RViz 中的显示
:width: 100%

`diana3_duo`（`robot_type:=diana3_duo`）
```

```{figure} ../../_static/images/ros2-description-diana7_duo.png
:alt: `diana7_duo` 在 RViz 中的显示
:width: 100%

`diana7_duo`（`robot_type:=diana7_duo`）
```

```{figure} ../../_static/images/ros2-description-diana7g2_duo.png
:alt: `diana7g2_duo` 在 RViz 中的显示
:width: 100%

`diana7g2_duo`（`robot_type:=diana7g2_duo`）
```

## 生成 URDF

不安装 ROS 2 也可以生成 URDF 和 SRDF 文件：在 `diana_description` 源码目录中运行 `scripts/create_urdf.sh`。脚本先构建名为 `urdf_creation` 的 Docker 镜像（基于 `osrf/ros:humble-desktop`，需要已安装 Docker 并能访问镜像仓库），再在容器内构建 `diana_description` 并调用 `scripts/create_urdf.py`，参数原样传给 `create_urdf.py`：

```bash
./scripts/create_urdf.sh diana3 --with-sc
```

| 参数 | 含义 |
| --- | --- |
| `robot_model` | 机型：`diana3`、`diana7`、`diana7g2`，或 `all`（全部三个机型）；不指定时不生成文件 |
| `--with-sc` | 在 URDF 中加入自碰撞胶囊体（对应 xacro 参数 `with_sc`） |
| `--no-prefix` | 去掉连杆、关节和可视化名称中的前缀（对应 xacro 参数 `no_prefix`） |
| `--abs-path` | 把 `package://diana_description` 替换成绝对路径 |
| `--host-dir` | 与 `--abs-path` 一起使用，指定写入 URDF 的主机目录 |
| `--no-ee`、`--robot-ee`、`--only-ee` | 末端执行器相关选项；`--robot-ee` 目前只接受默认值 `none`，当前版本没有可用的末端执行器 |

生成的 `<robot_type>.urdf` 和 `<robot_type>.srdf` 写入 `diana_description` 源码目录下的 `urdfs/` 目录。`scripts/visualize_diana.sh` 以同样的方式在容器中启动上一节的可视化（需要 X11 显示），参数原样传给 `visualize_diana.launch.py`，例如 `./scripts/visualize_diana.sh robot_type:=diana3`。

## xacro 参数

入口 xacro 可以直接展开，参数用 `名称:=值` 的形式传入。

### 单臂机型入口

适用于 `robots/<机型>/<机型>.urdf.xacro`（`diana3`、`diana7`、`diana7g2` 相同）：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_type` | 与入口文件对应的机型 | 机型标识。机械臂模型固定按入口文件的机型生成，该参数只用于 `gazebo:=true` 时 `world_joint` 的子连杆名称 |
| `arm_prefix` | 空 | 连杆和关节名称的前缀；非空时自动在末尾补一个下划线，多个机械臂时用来区分 |
| `no_prefix` | `false` | 为 `true` 时去掉连杆、关节和可视化名称中的前缀 |
| `with_sc` | `false` | 为 `true` 时为每个连杆增加 `<连杆名>_sc` 子连杆，其中包含 `collision_capsule.yaml` 定义的自碰撞胶囊体（半径外扩 0.03 m） |
| `gazebo` | `false` | 为 `true` 时不生成 `base` 连杆，改为 `world` 连杆和 `world_joint`，并加入 Gazebo 仿真所需的关节传动 |
| `xyz`、`rpy` | `0 0 0` | `gazebo:=true` 时 `world_joint` 的位置和姿态 |
| `hand` | `false` | 为 `true` 时按 `ee_id` 安装末端执行器；`ee_id` 为 `diana_hand` 时不添加任何连杆，其他取值需要 `end_effectors/<ee_id>/` 下的参数文件 |
| `ee_id` | 空 | 末端执行器标识，对应 `end_effectors/<ee_id>/` |
| `special_connection`、`xyz_ee`、`rpy_ee`、`tcp_xyz`、`tcp_rpy` | 空、`0 0 0` | 末端执行器的连接坐标系、相对法兰的位姿和 TCP 位姿 |
| `safety_distance` | `0.03` | 末端执行器碰撞体的安全距离，单位米 |
| `description_pkg` | `diana_description` | 网格所在的描述软件包名称 |

机械臂基座 `link0` 固定连接到 `base` 连杆。例如，展开 `diana3` 并加入自碰撞胶囊体：

```bash
ros2 run xacro xacro \
  $(ros2 pkg prefix diana_description)/share/diana_description/robots/diana3/diana3.urdf.xacro \
  with_sc:=true
```

对应的 SRDF 入口为 `robots/<机型>/<机型>.srdf.xacro`，参数为 `robot_type`、`arm_prefix`、`no_prefix`、`hand` 和 `ee_id`。它定义规划组 `<前缀>arm`（从 `<前缀>link0` 到 `<前缀>link8`）、预设姿态 `ready` 和 `extended`、从 `world` 到 `base` 的虚拟关节，以及不需要检测碰撞的连杆对。

### Diana Duo 入口

`robots/<机型>_duo/<机型>_duo.urdf.xacro` 在同一个双臂安装座上放置两条机械臂。两条机械臂相对安装座的位姿来自 `accessories/diana_duo_mount/kinematics.yaml` 中的 `diana_duo_mount_left` 和 `diana_duo_mount_right`，头部位姿来自 `accessories/diana_head/kinematics.yaml`。

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `robot_types` | 由目录决定，例如 `diana7_duo` 为 `['diana7','diana7']` | 左、右机械臂的机型列表 |
| `arm_prefixes` | `['left','right']` | 左、右机械臂的名称前缀列表 |
| `no_prefix` | `false` | 为 `true` 时去掉连杆、关节和可视化名称中的前缀 |
| `with_sc` | `false` | 为 `true` 时加入自碰撞胶囊体，含义同单臂入口 |
| `base_mount` | `base` | 安装座所连接的父坐标系名称；为 `base` 时入口文件自己创建 `base` 连杆 |
| `hand` | `false` | 为 `true` 时按 `ee_id` 为两条机械臂安装末端执行器 |
| `ee_id` | `diana_hand` | 末端执行器标识 |
| `special_connection`、`xyz_ee`、`rpy_ee`、`tcp_xyz`、`tcp_rpy` | 空、`0 0 0`、`0 0 -π/4`、空、`0 0 0` | 末端执行器的连接坐标系、相对法兰的位姿和 TCP 位姿 |
| `safety_distance` | `0.03` | 末端执行器碰撞体的安全距离，单位米 |
| `description_pkg` | `diana_description` | 网格所在的描述软件包名称 |

对应的 SRDF 入口为 `robots/<机型>_duo/<机型>_duo.srdf.xacro`，参数为 `robot_types`、`arm_prefixes`、`hand` 和 `ee_id`，默认值与上表相同。它为每条机械臂定义一个规划组（例如 `left_diana7_arm`、`right_diana7_arm`），并排除安装座与机械臂、两条机械臂之间不需要检测的连杆对。生成 URDF 和 SRDF 时要使用同一组 `robot_types` 和 `arm_prefixes`。

`````{only} ros2_jazzy
```{note}
Diana Duo 入口不包含 `ros2_control` 配置，也没有 `gazebo` 参数。在 Jazzy 中，实机所需的各臂 IP（`robot_ips`）和 `ros2_control` 配置由 [`diana_bringup`](jazzy/packages/diana_bringup.md) 的 `urdf/diana_duo.urdf.xacro` 加入，Gazebo 仿真所需的配置由 [`diana_gazebo_bringup`](jazzy/packages/diana_gazebo_bringup.md) 加入。Humble 没有为 Diana Duo 加入 `ros2_control` 配置的 xacro，也没有对应的启动文件，因此无法直接用于实机或 Gazebo 仿真。
```
`````

`````{only} not ros2_jazzy
```{note}
Diana Duo 入口不包含 `ros2_control` 配置，也没有 `gazebo` 参数。`diana_ros2` Humble 没有为 Diana Duo 加入 `ros2_control` 配置的 xacro，也没有对应的启动文件，因此无法直接用于实机或 Gazebo 仿真。
```
`````

## 被其他软件包使用

````{only} ros2_jazzy
下表按发行版分开列出，两个分支的包结构略有不同。
````

````{only} ros2_jazzy
**Humble**
````

| 软件包 | 使用方式 |
| --- | --- |
| [`diana_bringup`](humble/packages/diana_bringup.md) | `urdf/diana_arm.urdf.xacro` 包含 `robots/<robot_type>/<robot_type>.urdf.xacro`，再加上 `diana_hardware` 的 `ros2_control/diana_arm.ros2_control.xacro`；`diana.launch.py` 展开该文件作为 `robot_description`；`example.launch.py` 启动 RViz 时使用 `rviz/visualize_diana.rviz` |
| [`diana_moveit_config`](humble/packages/diana_moveit_config.md) | `moveit.launch.py` 展开 `diana_bringup` 的 `urdf/diana_arm.urdf.xacro`，`move_group.launch.py` 直接展开 `robots/<robot_type>/<robot_type>.urdf.xacro`；两者都展开 `robots/<robot_type>/<robot_type>.srdf.xacro` 作为 `robot_description_semantic` |
| [`diana_gazebo_bringup`](humble/packages/diana_gazebo_bringup.md) | `urdf/diana_arm.gazebo.xacro` 包含单臂入口，再加上 `ros2_control` 和 Gazebo 插件配置，由 `gazebo_diana_arm_example_controller.launch.py` 以 `gazebo:=true` 展开；`visualize_diana_robot.launch.py` 以 `gazebo:=true` 直接展开单臂入口。两个启动文件都把 `diana_description` 所在目录加入 Gazebo 的资源搜索路径 `GZ_SIM_RESOURCE_PATH`，并使用 `rviz/visualize_diana.rviz` |
| `diana_gazebo_hardware` | 运行时以 `no_prefix:=true hand:=false gazebo:=false` 展开 `robots/<robot_type>/<robot_type>.urdf.xacro`，生成不带前缀的单臂模型，用于导出机器人模型接口 |
| [`diana_hardware`](humble/packages/diana_hardware.md) | 只作为测试依赖 |

````{only} ros2_jazzy
**Jazzy**

| 软件包 | 使用方式 |
| --- | --- |
| [`diana_bringup`](jazzy/packages/diana_bringup.md) | `urdf/diana.urdf.xacro` 包含 `robots/<robot_type>/<robot_type>.urdf.xacro`，再加上 ros2_control 配置；`urdf/diana_duo.urdf.xacro` 包含 `robots/<机型>_duo/<机型>_duo.urdf.xacro`（目录取 `robot_types` 的第一个元素），再为每条机械臂加上 ros2_control 配置；`diana_duo.launch.py` 展开对应的 `<机型>_duo.srdf.xacro` 作为语义描述 |
| [`diana_moveit_config`](jazzy/packages/diana_moveit_config.md) | `moveit.launch.py` 和 `move_group.launch.py` 展开 `robots/<robot_type>/<robot_type>.srdf.xacro` 作为 `robot_description_semantic`；`move_group_duo.launch.py` 展开 `robots/<机型>_duo/<机型>_duo.srdf.xacro`（目录同样取 `robot_types` 的第一个元素） |
| [`diana_gazebo_bringup`](jazzy/packages/diana_gazebo_bringup.md) | `urdf/diana.gazebo.urdf.xacro` 包含单臂入口，`urdf/diana_duo.gazebo.urdf.xacro` 和 `urdf/diana_duo_with_sensors.gazebo.urdf.xacro` 包含 Diana Duo 入口；启动文件把 `diana_description` 所在目录加入 Gazebo 的资源搜索路径 `GZ_SIM_RESOURCE_PATH` |
| `diana_gazebo_hardware` | 运行时展开 `robots/<robot_type>/<robot_type>.urdf.xacro`，生成不带前缀的单臂模型，用于导出机器人模型接口 |
| [`diana_selfcollision`](jazzy/packages/diana_selfcollision.md) | 运行时依赖本软件包；Diana Duo 的 URDF 和 SRDF 由本软件包生成 |
````


用户自己的软件包可以用同样的方式引用，例如在 xacro 中使用 `$(find diana_description)/robots/diana3/diana3.urdf.xacro`。
