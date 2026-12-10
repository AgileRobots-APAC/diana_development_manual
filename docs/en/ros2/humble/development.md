# Development Setup

The following steps are performed on an Ubuntu 22.04 development PC. A real robot is not needed for model visualization or simulation; before connecting to a real robot, complete the [Network Setup](../../programming/network.md) first.

## Version Requirements

```{important}
ROS 2 Humble is based on Ubuntu 22.04, and we strongly recommend using `diana_ros2` Humble with Ubuntu 22.04.
```

| Component | Supported version |
| --- | --- |
| Ubuntu | 22.04 |
| ROS 2 | Humble |
| libfranka for diana | 1.0.0 (the only version currently supported; a fork of libfranka 0.18.2, ROS package `libdiana`) |
| [diana_description](https://github.com/AgileRobots-APAC/diana_description.git) | The version pinned by `dependency.repos` in the source root (tag `0.2.3`) |

Do not build or run `diana_ros2` against an older libfranka. `dependency.repos` imports [libfranka for diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git) (pinned to tag `v1.0.0`); its `libdiana` package provides the CMake package `Diana`, and the headers and the `franka::` namespace are unchanged. The arm type is selected at runtime from `robot_type`, so one workspace serves all Diana models and switching models needs no rebuild.

## Install ROS 2 and Development Tools

Set up the package sources by following the [official ROS 2 Humble installation guide](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html), then install the desktop edition (needed for the RViz GUI) or the base edition, together with the development tools:

```bash
sudo apt install ros-humble-desktop ros-dev-tools
source /opt/ros/humble/setup.bash
```

For a command-line-only environment, `ros-humble-ros-base` can replace `ros-humble-desktop`.

## Get the Source and External Dependencies

Create a workspace and clone the `humble` branch of the `diana_ros2` source repository into `src`:

```bash
mkdir -p ~/diana_ros2_ws
cd ~/diana_ros2_ws
git clone -b humble https://github.com/AgileRobots-APAC/diana_ros2.git src
```

The `dependency.repos` file in the source root lists dependencies that are not part of the repository, including libfranka for diana pinned to `v1.0.0` (the `libdiana` package) and `diana_description` pinned to `0.2.3`. Import them with `vcs`:

```bash
vcs import src < src/dependency.repos --recursive --skip-existing
```

```{important}
Do not build after fetching only the main source; packages such as the robot description would be missing. Fetching the source and importing `diana_description` requires the corresponding access permissions.
```

## Install Dependencies and Build

```bash
rosdep update
rosdep install --from-paths src --ignore-src --rosdistro humble -y
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
```

In every new terminal, source `/opt/ros/humble/setup.bash` and the workspace's `install/setup.bash` again.

## Install Gazebo Simulation Dependencies (Optional)

This step is only needed for Gazebo simulation, for example the "Model Visualization and Gazebo Simulation" part of the [Quick Start](quick_start.md) and [diana_gazebo_bringup](packages/diana_gazebo_bringup.md). You can skip it if you only use a real robot or fake hardware. Gazebo simulation needs the following apt packages (all of them are in the install list of the source `Dockerfile`):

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

`diana_gazebo_hardware` additionally depends on `pinocchio`, `libdiana`, `hardware_interface`, `realtime_tools` and others, which the `rosdep install` step above has already installed. When you use the container described below, these dependencies are already included in the image.

## Configure Realtime Permissions

The `controller_manager` runs at 1 kHz with a high realtime thread priority (`update_rate` is `1000` and `thread_priority` is `98` in `diana_bringup/config/controllers.yaml`). When running on a real robot, the user needs realtime scheduling permissions. The `limits.conf` file in the source root gives the required limits:

```text
@realtime soft rtprio 99
@realtime soft priority 99
@realtime soft memlock 102400
@realtime hard rtprio 99
@realtime hard priority 99
@realtime hard memlock 102400
```

On the host, create a `realtime` group, add the current user to it, and add these limits to `/etc/security/limits.conf`, then log in again for them to take effect:

```bash
sudo groupadd realtime
sudo usermod -aG realtime $USER
sudo tee -a /etc/security/limits.conf < src/limits.conf
```

For kernel, network, and thread configuration in detail, see [Realtime Network and System Configuration](../../fci/realtime_network.md).

## Use the Dev Container (Optional)

The source includes `.devcontainer/devcontainer.json`. The recommended way is to open it directly with the VS Code Dev Containers extension, so ROS 2 does not need to be installed on the host. The image is based on `ros:humble-ros-base`, and building it already imports `dependency.repos` and installs the dependencies with `rosdep`. Install Docker, VS Code, and the Dev Containers extension on the host first.

Clone the source and open it with VS Code:

```bash
git clone -b humble https://github.com/AgileRobots-APAC/diana_ros2.git
cd diana_ros2
code .
```

In VS Code, run:

```text
Dev Containers: Reopen in Container
```

```{note}
The first start has to build the development image, which may take a while.
```

The container behaves as follows:

- Before it starts, a `.env` file (user ID, group ID, and container name) is written automatically, so you do not need to create it; the container is named `<source directory name>_humble`.
- The working directory is `/ros2_ws`, the source directory is mounted at `/ros2_ws/src`, and `/dev` is mounted as well. The container uses the `host` network and runs in `privileged` mode, and `limits.conf` is mounted as `/etc/security/limits.conf` inside the container.
- The container has the `SYS_NICE` capability, `rtprio` is limited to `99`, and `rttime` is unlimited.
- `diana_entrypoint.sh` runs `vcs import` at every start to import the dependencies in `dependency.repos` into `/ros2_ws/src` (existing directories are skipped).
- GUI applications (RViz, Gazebo) rely on `DISPLAY` and the `/tmp/.X11-unix` mount.

Inside the container, open a terminal in VS Code, go to `/ros2_ws`, run `colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release`, and source `install/setup.bash`.

## Check the Installation

After sourcing the workspace, confirm that the packages are visible:

```bash
ros2 pkg list | grep diana
```

You can then verify model visualization, simulation, or controllers with the commands on each package page; commands that involve a real robot carry safety notes on those pages.
