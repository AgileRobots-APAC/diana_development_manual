# Quick Start (Linux)

```{important}
Before using any FCI feature, switch the robot to **Collaborative mode** on the teach pendant. FCI cannot be used to connect to or control the robot in another mode.
```

This workflow installs libfranka for diana on Linux, runs a read-only example to read the robot state, and shows how your own application connects to the robot.

## 1. Choose an Installation Method

| Scenario | Method |
|---|---|
| Use FCI in your own application | Install the deb package (method A) |
| Only run or modify the examples, or modify the library itself | Build from source (method B) |

First complete dependency, controller-FCI, and network preparation in [Development Preparation](development.md).

### Method A: Install the deb Package

The libfranka for diana deb package is built manually by the repository's GitHub Actions workflow `Build the libdiana Debian Package`; the result (`libdiana_<version>_<arch>.deb`) is in the Artifacts of the workflow run. Install it with:

```bash
sudo apt install ./libdiana_1.0.0_amd64.deb
```

The deb package conflicts with the old `libfranka` and `ros-*-libfranka` packages, and apt asks you to remove them first; see the notes on the old libfranka in [Development Preparation](development.md). The deb package installs under `/usr`: the library in `/usr/lib/`, the headers in `/usr/include/libdiana/`, and the examples in `/usr/bin/libdiana-examples/`.

### Method B: Build from Source

```bash
git clone https://github.com/AgileRobots-APAC/libfranka_for_diana.git
cd libfranka_for_diana
cmake -S . -B build -DBUILD_EXAMPLES=ON
cmake --build build
```

The C++ example executables are in `build/examples/`.

## 2. Minimal Read-Only Validation

Start with state reading, which does not send a motion target. The **first argument is the robot model** (`diana3`, `diana7`, or `diana7g2`) and the second is the robot IP; replace it with the site value:

```bash
./build/examples/echo_robot_state diana7 192.168.10.75
```

The model must match the physical robot: on connect the library compares it with the model reported by the controller, and a mismatch throws `ArmTypeMismatchException`.

The examples require a realtime kernel by default. If you only want to read the state and have no realtime kernel yet, add `--ignore-realtime` anywhere on the command line:

```bash
./build/examples/echo_robot_state diana7 192.168.10.75 --ignore-realtime
```

`communication_test` is not a read-only check: it first moves to an initial pose, then opens a torque-control session and sends zero torque. Run it only after site safety conditions are satisfied.

## 3. Use It in Your Own Application

CMake:

```cmake
find_package(Diana REQUIRED)
target_link_libraries(my_app PRIVATE Diana::Diana)
```

The `#include <franka/robot.h>` lines and the `franka::` namespace in C++ code stay the same, but the model must be passed when constructing a `Robot`:

```cpp
#include <franka/robot.h>

franka::Robot robot("192.168.10.75", franka::ArmType::kDiana7);
```

One process can control robots of different models at the same time:

```cpp
franka::Robot left("192.168.10.75", franka::ArmType::kDiana3);
franka::Robot right("192.168.10.76", franka::ArmType::kDiana7);
```

For migrating from an old libfranka or the overlay, see [Development Preparation](development.md).

## 4. Connection Lifecycle

```text
confirm the robot is ready for FCI → create the Robot connection (model is checked)
    → read state or enter a control callback → exit the control loop normally
    → release connection resources
```

Callback failures commonly result from timeout, discontinuous targets, limits, network jitter, or a control-mode mismatch. Complete realtime network and system preparation before entering realtime control.

```{warning}
A successful build or read-only example does not authorize motion. Before running any example that sends position, velocity, or torque commands, confirm personnel clearance, fixtures, workpieces, cables, velocity, torque, emergency-stop access, and the exit path. The joint conventions of Diana differ from Franka (for example joint 4 is opposite); never send Franka poses to a Diana.
```

## 5. Python Interface (Optional)

Install from the root of the `libfranka_for_diana` repository. The Python distribution and import name are both `pylibdiana`:

```bash
pip3 install .
```

```python
from pylibdiana import ArmType, Robot

robot = Robot("192.168.10.75", ArmType.kDiana7)
```

Run an example:

```bash
python3 pylibfranka/examples/print_robot_state.py --arm diana7 --ip 192.168.10.75
```

```{attention}
The Python build does not compile the C++ examples by default. After a successful build you can run the programs with `python3`. numpy must be installed; in offline environments use `pip3 install . --no-build-isolation`.
```
