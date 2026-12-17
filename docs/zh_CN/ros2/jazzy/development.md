# 开发准备

以下步骤在 Ubuntu 24.04 开发 PC 上进行。仅做模型可视化或仿真时不需要连接真实机械臂；连接实机前请先完成[网络配置](../../programming/network.md)。不要在 Jazzy 工作空间中使用 Humble 的命令。

## 版本要求

```{important}
ROS 2 Jazzy 基于 Ubuntu 24.04，强烈建议在 Ubuntu 24.04 上使用 `diana_ros2` Jazzy。
```

| 组件 | 支持的版本 |
| --- | --- |
| Ubuntu | 24.04 |
| ROS 2 | Jazzy |
| libfranka for diana | 1.0.0（目前唯一支持的版本；基于 libfranka 0.18.2 的 fork，ROS 软件包名 `libdiana`） |
| [diana_description](https://github.com/AgileRobots-APAC/diana_description.git) | 所检出源码根目录 `dependency.repos` 中固定的版本 |

`dependency.repos` 把 [libfranka for diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git)（固定 tag `v1.0.0`）导入到 `src/libfranka_for_diana`；它的 ROS 软件包名是 `libdiana`，CMake 包名是 `Diana`，头文件和 `franka::` 命名空间保持不变。机型在运行时按 `robot_type` 选择，同一个工作空间可以用于所有 Diana 机型，换机型不需要重新编译。

## 安装 ROS 2 与开发工具

先按 [ROS 2 Jazzy 官方安装说明](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)配置软件源，然后安装桌面版（需要 RViz 图形界面）或基础版，并安装开发工具：

```bash
sudo apt install ros-jazzy-desktop ros-dev-tools
source /opt/ros/jazzy/setup.bash
```

只需要命令行环境时，可以用 `ros-jazzy-ros-base` 代替 `ros-jazzy-desktop`。

## 安装 libfranka for diana

构建 `diana_hardware` 等软件包需要 libfranka for diana（`libdiana` 软件包）。无需单独安装：下一步用 `vcs` 导入，构建步骤会在工作空间中一并编译。

## 获取源码和外部依赖

创建工作空间，并把 Diana ROS 2 源码仓库克隆到 `src`：

```bash
mkdir -p ~/diana_ros2_ws
cd ~/diana_ros2_ws
git clone -b jazzy https://github.com/AgileRobots-APAC/diana_ros2.git src
```

源码根目录的 `dependency.repos` 记录了不在仓库内的外部依赖，用 `vcs` 导入：

```bash
vcs import src < src/dependency.repos --recursive --skip-existing
```

```{important}
不要只获取主源码就直接构建，否则会缺少构建所需的外部软件包。`diana_description` 不在主源码中，由 `dependency.repos` 导入。
```

## 安装依赖并构建

```bash
rosdep update
rosdep install --from-paths src --ignore-src --rosdistro jazzy -y
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=OFF
source install/setup.bash
```

`--symlink-install` 可以减少磁盘占用，并方便修改源码后重新构建。`BUILD_TESTS=OFF` 关闭的是依赖库（libfranka for diana）自带的测试；ROS 软件包的测试由另一个选项 `BUILD_TESTING` 控制。在新终端中需要重新加载 `/opt/ros/jazzy/setup.bash` 和工作空间的 `install/setup.bash`。

Gazebo 仿真所需的 `ros_gz`、`gz_ros2_control` 等依赖在软件包的 `package.xml` 中声明，由上面的 `rosdep install` 一并安装，不需要单独执行 `apt`。仿真的使用方法见 [diana_gazebo_bringup](packages/diana_gazebo_bringup.md)。

## 配置实时权限

`controller_manager` 以 1 kHz 运行，并使用较高的实时线程优先级（`diana_bringup/config/controllers.yaml` 中 `update_rate` 为 `1000`，`thread_priority` 为 `97`）。在实机上运行时，运行用户需要有足够高的实时调度权限。下面是一组可用的限制值：

```text
@realtime soft rtprio 99
@realtime soft priority 99
@realtime soft memlock 102400
@realtime hard rtprio 99
@realtime hard priority 99
@realtime hard memlock 102400
```

在主机上，创建 `realtime` 用户组、把当前用户加入该组，并把上述限制写入 `/etc/security/limits.conf`，然后重新登录使其生效：

```bash
sudo groupadd realtime
sudo usermod -aG realtime $USER
sudo tee -a /etc/security/limits.conf <<'EOF'
@realtime soft rtprio 99
@realtime soft priority 99
@realtime soft memlock 102400
@realtime hard rtprio 99
@realtime hard priority 99
@realtime hard memlock 102400
EOF
```

内核实时性、网络和线程配置的详细说明参见[实时网络与系统配置](../../fci/realtime_network.md)。

## 使用 Docker（可选）

源码中带有 `Dockerfile`（基于 `ros:jazzy-ros-base`）、`docker-compose.yml` 和 `.devcontainer/devcontainer.json`，无需在宿主机安装 ROS 2 就能得到可复现的 Jazzy 环境；宿主机不是 Ubuntu 24.04 时推荐使用 Docker。容器入口脚本会把 `dependency.repos` 中的依赖导入 `/ros2_ws/src`（已有的检出会被跳过）。先克隆源码：

```bash
git clone -b jazzy https://github.com/AgileRobots-APAC/diana_ros2.git
cd diana_ros2
```

**命令行使用 Docker Compose：**

```bash
echo -e "USER_UID=$(id -u $USER)\nUSER_GID=$(id -g $USER)\nCONTAINER_NAME=diana_ros2" > .env
docker compose build
docker compose up -d
docker exec -it diana_ros2 /bin/bash
```

在容器中构建并 source 工作空间：

```bash
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
```

用完后退出 shell，用 `docker compose down -t 0` 删除容器。

**Visual Studio Code Dev Containers：** 打开 `diana_ros2` 文件夹，在提示时选择 `Reopen in container`，容器会自动构建；然后在容器终端中执行同样的 `colcon build` 和 `source install/setup.bash`。

```{note}
与机器人通信时如果出现 UDP 接收超时，请不要使用 Docker Desktop，它可能无法提供可靠通信所需的实时能力；使用 Docker Engine 即可。实时内核是避免超时的关键。
```

## 检查安装

加载工作空间后，确认软件包可见：

```bash
ros2 pkg list | grep diana
```

随后可以按[快速开始](quick_start.md)和各软件包页面中的命令验证模型可视化、仿真或控制器；实机相关的命令在各页面中都带有安全提示。

## 运行测试（可选）

在工作空间中运行功能测试并跳过代码格式和 lint 检查，建议顺序执行，避免集成测试互相干扰：

```bash
colcon test --executor sequential --ctest-args -j1 -LE linter
colcon test-result --verbose
```

测试中可能出现警告。
