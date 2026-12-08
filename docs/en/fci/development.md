# Development Preparation

```{important}
Before using any FCI feature, switch the robot to **Collaborative mode** on the teach pendant. FCI cannot be used to connect to or control the robot in another mode.
```

FCI development requires:

- a C++ development environment;
- [libfranka for diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git) (the Diana fork of libfranka 0.18.2);
- Pinocchio 3.4.0;
- the network environment between the control PC and the robot.

Complete the robot connection test before running motion, torque, or impedance control programs.

```{important}
Before running any FCI program, confirm on the teach pendant that:

- **FCI mode is enabled** (its status is shown in green); without FCI enabled, the robot cannot be connected to or controlled through the FCI interface.
- The teach pendant stays in **Collaborative mode**; do not switch modes while a motion program runs.
- **Power On** has been clicked on the startup screen and the robot is powered on.
```

## Development Environment

| Item | Requirement |
| --- | --- |
| Operating system | Ubuntu 20.04 / Ubuntu 22.04 x86_64 |
| C++ standard | C++17 |
| Build tools | CMake, Ninja, GCC |
| FCI library | libfranka for diana 1.0.0 (based on libfranka 0.18.2) |
| Kinematics library | Pinocchio 3.4.0 |
| Dependencies | Eigen3, Boost, Poco, Threads |
| Network | Control PC and robot on the same subnet; wired connection recommended |

```{attention}
Note: Do not build or run Diana applications against the headers and shared libraries of the original libfranka (including old installs). All interfaces in this documentation are based on libfranka for diana 1.0.0 (itself based on libfranka 0.18.2).
```

## Environment Preparation

### 1. Obtain the Source Code

Download the project (there are no submodules and no patches any more):

```bash
git clone https://github.com/AgileRobots-APAC/libfranka_for_diana.git

cd libfranka_for_diana
```

Project structure:

```text
libfranka_for_diana/

├── include/          # headers (franka/…)
├── src/
├── common/           # libfranka-common (vendored in the repository)
├── examples/         # C++ examples
├── pylibfranka/      # Python bindings and examples (installed as pylibdiana)
├── test/
├── LICENSE
├── NOTICE
├── README.md
├── README.cn.md
└── CHANGELOG.md
```

You do not select a branch or apply a patch for a robot model. The model is given at runtime through `ArmType`; see “Robot Models and ArmType” in the [Overview](overview.md). To reproduce a release baseline, check out the corresponding tag or commit.

### 2. Handle an Old libfranka and the Overlay

The library, header directory, CMake package, and Python package of libfranka for diana all have new names (`libdiana.so`, `include/libdiana/`, `lib/cmake/Diana`, `pylibdiana`), so their files do not overwrite those of an old libfranka, and both can coexist when installed from source. However, **the API is not compatible, and an old libfranka must not be used for a Diana application**. The deb package declares a conflict with `libfranka` and `ros-*-libfranka`, so remove them before installing with the deb package.

Check what is installed:

```bash
ldconfig -p | grep -iE "franka|diana"
dpkg -l | grep -iE "franka|diana"
ls /usr/local/lib/cmake /usr/lib/cmake   # Franka = old libfranka, Diana = libfranka for diana
pip list 2>/dev/null | grep -iE "pylibfranka|pylibdiana"
```

To remove an old libfranka (optional):

- Debian package: `sudo apt remove libfranka 'ros-*-libfranka'`
- Built from source with `make install`: run `sudo xargs rm < install_manifest.txt` from the old build directory, or delete by hand `libfranka.so*` in the library directory, `franka/` and `research_interface/` in the include directory, and `lib/cmake/Franka/` (check both `/usr/local` and `/usr`), then run `sudo ldconfig`.
- Python: `pip uninstall pylibfranka pylibfranka-diana`

#### Migrating an Application from an Old Overlay or libfranka

1. CMake: change `find_package(Franka REQUIRED)` to `find_package(Diana REQUIRED)` and `Franka::Franka` to `Diana::Diana`.
2. Pass the model when constructing `franka::Robot`: `franka::Robot robot(ip, franka::ArmType::kDiana7);`. In Python use `Robot(ip, ArmType.kDiana7)` and import from `pylibdiana`.
3. `#include <franka/...>` and the `franka::` namespace stay as they are.
4. Rebuild the application against libfranka for diana; binaries built against an old libfranka must not be reused.
5. The per-model overlay branches, `patches/`, and `libfranka/examples/<model>/` are no longer used; the examples are all in `examples/`, with the model as the first command-line argument.

## 3. Development Environment Configuration

There are two ways to prepare the FCI development environment:

- VS Code Dev Container;
- native Ubuntu environment.

### 3.1 Using VS Code Dev Container

This option is suitable for development hosts with Docker installed.

The Dev Container automatically:

- installs build dependencies;
- builds Pinocchio 3.4.0;
- builds libfranka for diana;
- configures the FCI example runtime environment.

#### 3.1.1 Open the Dev Container

Enter the project:

```bash
cd libfranka_for_diana
```

Open it in VS Code:

```bash
code .
```

Run the following command in VS Code:

```text
Dev Containers: Reopen in Container
```

```{note}
The first startup needs to build the development image. Because Pinocchio and libfranka for diana are compiled during this process, the first startup may take a while.
```

#### 3.1.2 Container Environment Notes

The Dev Container is configured to support FCI communication and hardware debugging.

```{attention}
Robot network configuration still needs to be completed on the host machine.
```

```text
Control PC network card:
192.168.10.xxx (same subnet as the robot)
Robot controller:
192.168.10.75 (confirm the actual address)
```

#### 3.1.3 Build Example Programs

Enter the source tree:

```bash
cd /workspaces
```

Generate the build files:

```bash
cmake -S . \
      -B build \
      -DBUILD_EXAMPLES=ON
```

Build:

```bash
cmake --build build
```

After compilation, the Diana FCI example programs are available under:

```text
build/examples/
```

#### 3.1.4 Run a Test

For example (Diana7):

```bash
./build/examples/echo_robot_state diana7 <robot-ip>
```

The first argument is the robot model (`diana3`, `diana7`, or `diana7g2`), and `<robot-ip>` is the robot controller IP address. The model must match the physical robot, otherwise connecting throws `ArmTypeMismatchException`.

The examples require a realtime kernel by default; without one, add `--ignore-realtime` anywhere on the command line.

#### 3.1.5 Rebuild After Modifying Source Code

After modifying libfranka for diana or example code:

```bash
cd /workspaces

cmake --build build
```

The container does not need to be recreated.

If the CMake configuration is modified, regenerate the build files:

```bash
cmake -S . \
      -B build \
      -DBUILD_EXAMPLES=ON

cmake --build build
```

### 3.2 Using Native Ubuntu Environment

This option is suitable for:

- control PCs where Docker cannot be used;
- robot on-site control computers;
- environments that need to run FCI programs directly.

This method requires manual installation of:

- build dependencies;
- Pinocchio 3.4.0;
- libfranka for diana.

#### 3.2.1 Check the System Environment

View the Ubuntu version:

```bash
lsb_release -a
```

View the system architecture:

```bash
uname -m
```

Recommended environment:

```text
Ubuntu 20.04 / Ubuntu 22.04

x86_64
```

#### 3.2.2 Install System Dependencies

Run:

```bash
sudo apt update

sudo apt install -y \
build-essential \
cmake \
git \
ninja-build \
pkg-config \
python3-dev \
python3-pip \
python3-numpy \
libboost-filesystem-dev \
libboost-system-dev \
libboost-serialization-dev \
libconsole-bridge-dev \
libeigen3-dev \
libfmt-dev \
libpoco-dev \
libtinyxml2-dev \
liburdfdom-dev
```

Check the tools:

```bash
cmake --version

g++ --version

ninja --version
```

#### 3.2.3 Build and Install Pinocchio 3.4.0

Enter a temporary directory:

```bash
cd /tmp
```

Download the source code:

```bash
git clone --recursive \
--branch v3.4.0 \
https://github.com/stack-of-tasks/pinocchio.git
```

Enter the source tree:

```bash
cd /tmp/pinocchio
```

Initialize submodules:

```bash
git submodule update --init --recursive
```

Configure:

```bash
cmake -S /tmp/pinocchio \
      -B /tmp/pinocchio/build \
      -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/opt/openrobots \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DBUILD_TESTING=OFF \
      -DBUILD_PYTHON_INTERFACE=OFF \
      -DBUILD_WITH_COLLISION_SUPPORT=OFF \
      -DBUILD_WITH_CASADI_SUPPORT=OFF \
      -DINSTALL_DOCUMENTATION=OFF
```

Build:

```bash
cmake --build /tmp/pinocchio/build \
      -- -j$(getconf _NPROCESSORS_ONLN)
```

Install:

```bash
sudo cmake --install /tmp/pinocchio/build
```

Configure shared libraries:

```bash
sudo sh -c 'echo "/opt/openrobots/lib" > /etc/ld.so.conf.d/openrobots.conf'

sudo ldconfig
```

Check:

```bash
ldconfig -p | grep pinocchio
```

#### 3.2.4 Build libfranka for diana

Enter the source directory:

```bash
cd /path/to/libfranka_for_diana
```

Confirm the directory structure:

```text
libfranka_for_diana/

├── CMakeLists.txt
├── include/
├── src/
├── common/
├── examples/
└── pylibfranka/
```

##### Configure the Build

```bash
cmake -S . \
      -B build \
      -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DBUILD_TESTS=OFF \
      -DBUILD_EXAMPLES=ON \
      -DGENERATE_PYLIBFRANKA=ON \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_PREFIX_PATH=/opt/openrobots
```

Parameter description:

| Parameter | Description |
| --- | --- |
| `BUILD_TESTS` | Disables internal libfranka for diana tests |
| `BUILD_EXAMPLES` | Builds Diana FCI example programs |
| `GENERATE_PYLIBFRANKA` | Generates the Python interface (`pylibdiana`) |
| `CMAKE_PREFIX_PATH` | Specifies the Pinocchio installation path |

##### Build

```bash
cmake --build build \
      -- -j$(getconf _NPROCESSORS_ONLN)
```

##### Install

```bash
sudo cmake --install build

sudo ldconfig
```

After installation the library is `libdiana.so`, the headers are in `/usr/local/include/libdiana/`, the CMake package is `Diana`, and the examples are in `/usr/local/bin/libdiana-examples/` (the prefix is set by `CMAKE_INSTALL_PREFIX`; the deb package installs under `/usr`).

#### 3.2.5 Build Diana FCI Example Programs

Enter:

```bash
cd /path/to/libfranka_for_diana
```

Build:

```bash
cmake --build build
```

View generated programs:

```bash
ls build/examples
```

#### 3.2.6 Run the FCI Connection Test

Run:

```bash
./build/examples/echo_robot_state \
diana7 <robot-ip>
```

The program continuously prints robot state, then exits normally. It does not send motion or torque commands.

For another robot model, replace the first argument (`diana3`, `diana7`, `diana7g2`).

#### 3.2.7 Install Python Interface (Optional)

Install from the root of the `libfranka_for_diana` repository. The Python distribution and import name is `pylibdiana`:

```bash
pip3 install .
```

```{attention}
Python compilation does not build the C++ examples by default. After the build succeeds, the programs can be run with `python3`.
```

## Pre-Connection Checks

Before running a program, confirm that:

1. FCI is enabled on the controller;
2. the control PC and robot are on the same subnet;
3. the network connection is normal;
4. the robot is powered on;
5. the teach pendant is in Collaborative mode.

## Safety Notes

```{warning}

A successful build or connection test does not mean that motion control can be executed directly.

Before running any motion, torque, or impedance control program, confirm the on-site safety environment and prepare the emergency stop.

```
