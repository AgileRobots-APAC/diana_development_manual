# Development Setup

The following steps are performed on an Ubuntu 24.04 development PC. Model visualization and simulation do not need a real robot; complete the [Network Setup](../../programming/network.md) before connecting to a real robot. Do not use Humble commands in a Jazzy workspace.

## Version Requirements

```{important}
ROS 2 Jazzy is based on Ubuntu 24.04. Using `diana_ros2` Jazzy on Ubuntu 24.04 is strongly recommended.
```

| Component | Supported version |
| --- | --- |
| Ubuntu | 24.04 |
| ROS 2 | Jazzy |
| libfranka for diana | 1.0.0 (the only version currently supported; a fork of libfranka 0.18.2, ROS package `libdiana`) |
| [diana_description](https://github.com/AgileRobots-APAC/diana_description.git) | The version pinned by `dependency.repos` in the source root (tag `0.2.3`) |

`dependency.repos` imports [libfranka for diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git) (pinned to tag `v1.0.0`) into `src/libfranka_for_diana`; its ROS package is `libdiana` and its CMake package is `Diana`, and the headers and the `franka::` namespace are retained. The arm type is selected at runtime from `robot_type`, so one workspace serves all Diana models and switching models needs no rebuild.

## Install ROS 2 and Development Tools

Configure the package sources by following the [official ROS 2 Jazzy installation guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html), then install the desktop edition (needed for the RViz GUI) or the base edition, plus the development tools:

```bash
sudo apt install ros-jazzy-desktop ros-dev-tools
source /opt/ros/jazzy/setup.bash
```

For a command-line-only environment, use `ros-jazzy-ros-base` instead of `ros-jazzy-desktop`.

## Install libfranka for diana

Building `diana_hardware` and the other packages requires libfranka for diana (the `libdiana` package). You do not need to install it separately: the next step imports it with `vcs` and the build step compiles it in the workspace.

## Get the Source and External Dependencies

Create a workspace and clone the Diana ROS 2 source repository into `src`:

```bash
mkdir -p ~/diana_ros2_ws
cd ~/diana_ros2_ws
git clone -b jazzy https://github.com/AgileRobots-APAC/diana_ros2.git src
```

`dependency.repos` in the source root lists the external dependencies that are not part of the repository. Import them with `vcs`:

```bash
vcs import src < src/dependency.repos --recursive --skip-existing
```

```{important}
Do not build only the main source: the external packages needed for the build would be missing. `diana_description` is not part of the main source; it is imported through `dependency.repos`.
```

## Install Dependencies and Build

```bash
rosdep update
rosdep install --from-paths src --ignore-src --rosdistro jazzy -y
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=OFF
source install/setup.bash
```

`--symlink-install` reduces disk usage and makes rebuilding after source changes easier. `BUILD_TESTS=OFF` disables the test suite of the dependency library (libfranka for diana); the ROS package tests are controlled by the separate `BUILD_TESTING` option. In a new terminal, source `/opt/ros/jazzy/setup.bash` and the workspace `install/setup.bash` again.

The dependencies needed by the Gazebo simulation, such as `ros_gz` and `gz_ros2_control`, are declared in the `package.xml` files and installed by the `rosdep install` command above, so no separate `apt` step is needed. See [diana_gazebo_bringup](packages/diana_gazebo_bringup.md) for how to use the simulation.

## Configure Real-Time Permissions

`controller_manager` runs at 1 kHz with a high real-time thread priority (`update_rate` is `1000` and `thread_priority` is `97` in `diana_bringup/config/controllers.yaml`). On a real robot, the user running it needs sufficiently high real-time scheduling permissions. The following limits work:

```text
@realtime soft rtprio 99
@realtime soft priority 99
@realtime soft memlock 102400
@realtime hard rtprio 99
@realtime hard priority 99
@realtime hard memlock 102400
```

On the host, create the `realtime` group, add the current user to it, and write the limits to `/etc/security/limits.conf`, then log in again for them to take effect:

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

For details on kernel real-time behavior, networking, and thread configuration, see [Realtime Network and System Configuration](../../fci/realtime_network.md).

## Use Docker (Optional)

The source includes a `Dockerfile` (based on `ros:jazzy-ros-base`), a `docker-compose.yml`, and `.devcontainer/devcontainer.json`, which provide a reproducible Jazzy environment without installing ROS 2 on the host; Docker is recommended when the host does not run Ubuntu 24.04. The container entrypoint imports the dependencies listed in `dependency.repos` into `/ros2_ws/src` (existing checkouts are skipped). Clone the source first:

```bash
git clone -b jazzy https://github.com/AgileRobots-APAC/diana_ros2.git
cd diana_ros2
```

**Docker Compose from the command line:**

```bash
echo -e "USER_UID=$(id -u $USER)\nUSER_GID=$(id -g $USER)\nCONTAINER_NAME=diana_ros2" > .env
docker compose build
docker compose up -d
docker exec -it diana_ros2 /bin/bash
```

Inside the container, build and source the workspace:

```bash
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
```

When you are done, leave the shell and delete the container with `docker compose down -t 0`.

**Dev Containers in Visual Studio Code:** open the `diana_ros2` folder and choose `Reopen in container` when prompted; the container is built automatically. Then run the same `colcon build` and `source install/setup.bash` commands in the container terminal.

```{note}
If a UDP receive timeout occurs while communicating with the robot, do not use Docker Desktop, which may not provide the real-time capabilities needed for reliable communication; Docker Engine is sufficient. A real-time kernel is essential to prevent timeouts.
```

## Check the Installation

After sourcing the workspace, confirm that the packages are visible:

```bash
ros2 pkg list | grep diana
```

Then verify model visualization, simulation, or controllers with the commands in the [Quick Start](quick_start.md) and the package pages. Commands that involve a real robot carry safety notes on each page.

## Run the Tests (Optional)

To run the functional tests while excluding code formatting and linting checks, run the following in the workspace. Sequential execution is recommended to avoid interference between integration tests:

```bash
colcon test --executor sequential --ctest-args -j1 -LE linter
colcon test-result --verbose
```

Warnings can be expected.
