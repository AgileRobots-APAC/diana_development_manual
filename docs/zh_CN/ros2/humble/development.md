# 开发准备

以下步骤在 Ubuntu 22.04 开发 PC 上进行。仅做模型可视化或仿真时不需要连接真实机械臂；连接实机前请先完成[网络配置](../../programming/network.md)。

## 版本要求

```{important}
ROS 2 Humble 基于 Ubuntu 22.04，强烈建议在 Ubuntu 22.04 上使用 `diana_ros2` Humble。
```

| 组件 | 支持的版本 |
| --- | --- |
| Ubuntu | 22.04 |
| ROS 2 | Humble |
| libfranka for diana | 1.0.0（目前唯一支持的版本；基于 libfranka 0.18.2 的 fork，ROS 软件包名 `libdiana`） |
| [diana_description](https://github.com/AgileRobots-APAC/diana_description.git) | 源码根目录 `dependency.repos` 中固定的版本（tag `0.2.3`） |

不能用旧版 libfranka 编译或运行 `diana_ros2`。`dependency.repos` 导入 [libfranka for diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git)（固定 tag `v1.0.0`），其中的 `libdiana` 软件包提供 CMake 包 `Diana`；头文件和 `franka::` 命名空间保持不变。机型在运行时按 `robot_type` 选择，同一个工作空间可以用于所有 Diana 机型，换机型不需要重新编译。

## 安装 ROS 2 与开发工具

先按 [ROS 2 Humble 官方安装说明](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)配置软件源，然后安装桌面版（需要 RViz 图形界面）或基础版，并安装开发工具：

```bash
sudo apt install ros-humble-desktop ros-dev-tools
source /opt/ros/humble/setup.bash
```

只需要命令行环境时，可以用 `ros-humble-ros-base` 代替 `ros-humble-desktop`。

## 获取源码和外部依赖

创建工作空间，并把 `diana_ros2` 源码仓库的 `humble` 分支克隆到 `src`：

```bash
mkdir -p ~/diana_ros2_ws
cd ~/diana_ros2_ws
git clone -b humble https://github.com/AgileRobots-APAC/diana_ros2.git src
```

源码根目录的 `dependency.repos` 记录了不在仓库内的依赖，包括固定到 `v1.0.0` 的 libfranka for diana（`libdiana` 软件包）和固定到 `0.2.3` 的 `diana_description`。用 `vcs` 导入：

```bash
vcs import src < src/dependency.repos --recursive --skip-existing
```

```{important}
不要只获取主源码就直接构建，否则会缺少机器人描述等软件包。获取源码和导入 `diana_description` 需要相应的访问权限。
```

## 安装依赖并构建

```bash
rosdep update
rosdep install --from-paths src --ignore-src --rosdistro humble -y
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
```

在新终端中需要重新加载 `/opt/ros/humble/setup.bash` 和工作空间的 `install/setup.bash`。

## 安装 Gazebo 仿真依赖（可选）

只有使用 Gazebo 仿真时才需要这一步，例如[快速开始](quick_start.md)中的“模型可视化与 Gazebo 仿真”和 [diana_gazebo_bringup](packages/diana_gazebo_bringup.md)。仅使用真实机械臂或模拟硬件时可以跳过。Gazebo 仿真需要以下 apt 软件包（均包含在源码 `Dockerfile` 的安装列表中）：

```bash
sudo apt update
sudo apt install -y \
  ros-humble-ros-gz \
  ros-humble-gz-ros2-control \
  ros-humble-sdformat-urdf \
  ros-humble-joint-state-publisher \
  ros-humble-joint-state-broadcaster \
  ros-humble-ros2controlcli \
  ros-humble-controller-manager \
  ros-humble-rviz2 \
  ros-humble-xacro \
  libignition-gazebo6-dev \
  libignition-plugin-dev
```

`diana_gazebo_hardware` 还依赖 `pinocchio`、`libdiana`、`hardware_interface`、`realtime_tools` 等，它们已经由上一步的 `rosdep install` 安装。使用下文的容器时，这些依赖已经包含在镜像中。

## 配置实时权限

`controller_manager` 以 1 kHz 运行，并使用较高的实时线程优先级（`diana_bringup/config/controllers.yaml` 中 `update_rate` 为 `1000`，`thread_priority` 为 `98`）。在实机上运行时，运行用户需要有实时调度权限，源码根目录的 `limits.conf` 给出了所需的限制：

```text
@realtime soft rtprio 99
@realtime soft priority 99
@realtime soft memlock 102400
@realtime hard rtprio 99
@realtime hard priority 99
@realtime hard memlock 102400
```

在主机上，创建 `realtime` 用户组、把当前用户加入该组，并把这些限制写入 `/etc/security/limits.conf`，然后重新登录使其生效：

```bash
sudo groupadd realtime
sudo usermod -aG realtime $USER
sudo tee -a /etc/security/limits.conf < src/limits.conf
```

内核实时性、网络和线程配置的详细说明参见[实时网络与系统配置](../../fci/realtime_network.md)。

## 使用开发容器（可选）

源码自带 `.devcontainer/devcontainer.json`，推荐直接用 VS Code 的 Dev Containers 打开，不必在主机安装 ROS 2。镜像基于 `ros:humble-ros-base`，构建时已经导入 `dependency.repos` 并用 `rosdep` 安装依赖。使用前需要在主机安装 Docker、VS Code 和 Dev Containers 扩展。

克隆源码并用 VS Code 打开：

```bash
git clone -b humble https://github.com/AgileRobots-APAC/diana_ros2.git
cd diana_ros2
code .
```

在 VS Code 中执行：

```text
Dev Containers: Reopen in Container
```

```{note}
首次启动需要构建开发镜像，时间可能较长。
```

容器的行为如下：

- 启动前会自动写入 `.env`（用户 ID、组 ID 和容器名），不需要手动创建；容器名为 `<源码目录名>_humble`。
- 工作目录为 `/ros2_ws`，源码目录挂载到 `/ros2_ws/src`，`/dev` 一并挂载；容器使用 `host` 网络并以 `privileged` 模式运行，`limits.conf` 挂载为容器内的 `/etc/security/limits.conf`。
- 容器获得 `SYS_NICE` 能力，`rtprio` 限制为 `99`，`rttime` 不受限制。
- `diana_entrypoint.sh` 在每次启动时执行 `vcs import`，把 `dependency.repos` 中的依赖导入 `/ros2_ws/src`（已存在的目录会跳过）。
- 图形界面（RViz、Gazebo）依赖 `DISPLAY` 与 `/tmp/.X11-unix` 挂载。

进入容器后，在 VS Code 的终端中进入 `/ros2_ws`，执行 `colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release` 并加载 `install/setup.bash`。

## 检查安装

加载工作空间后，确认软件包可见：

```bash
ros2 pkg list | grep diana
```

随后可以按各软件包页面中的命令验证模型可视化、仿真或控制器；实机相关的命令在各页面中都带有安全提示。
