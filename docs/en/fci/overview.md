# Overview and Version Requirements

```{important}
Before using any FCI feature, switch the robot to **Collaborative mode** on the teach pendant. FCI cannot be used to connect to or control the robot in another mode.
```

FCI (a Franka Control Interface-style realtime control interface) is intended for applications that need high-frequency, low-latency control. Diana FCI uses [libfranka_for_diana](https://github.com/AgileRobots-APAC/libfranka_for_diana) as its project entry point: a fork of upstream libfranka 0.18.2 whose built library is called **libfranka for diana** (`libdiana.so`, Python package `pylibdiana`). The robot model is selected at runtime through the `ArmType` argument, so one library can connect to different robot models, and one process can control several robots of different models at the same time. It provides direct C++ and Python examples, without ROS2.

## Scope

- Fixed-cycle external controllers.
- Joint position, joint velocity, Cartesian pose, and Cartesian velocity control.
- Torque control based on model terms, Jacobians, and external-torque estimates.
- Advanced applications that need realtime state, dynamics, and control feedback.

## Release Baseline

For realtime troubleshooting and application releases, record the following components as one set:

::::{div} release-baseline-chain
:::{div} release-baseline-step
<span class="release-baseline-index">01</span>
<div><strong>Controller software version and robot model</strong><small>Controller capability and the Diana model actually in use</small></div>
:::
:::{div} release-baseline-step
<span class="release-baseline-index">02</span>
<div><strong>libfranka for diana version</strong><small>For example <code>1.0.0</code> (deb package, source tag, or commit)</small></div>
:::
:::{div} release-baseline-step
<span class="release-baseline-index">03</span>
<div><strong><code>ArmType</code> passed by the application</strong><small><code>kDiana3</code>, <code>kDiana7</code>, or <code>kDiana7G2</code>; it must match the physical robot</small></div>
:::
:::{div} release-baseline-step
<span class="release-baseline-index">04</span>
<div><strong>This documentation release tag</strong><small>The documentation version that matches the components above</small></div>
:::
::::

## Versions and Project

| Item | Value |
|---|---|
| Project repository | [libfranka_for_diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git) |
| Built library | libdiana 1.0.0: `libdiana.so` (SOVERSION `1.0`), CMake package `Diana` (target `Diana::Diana`), Debian package `libdiana`, Python package `pylibdiana` |
| Upstream baseline | libfranka 0.18.2 (Franka Robotics GmbH, Apache-2.0); protocol implementation and kinematic/dynamic model unchanged |
| Supported robots | Diana3, Diana7, and Diana7G2, selected at runtime with `franka::ArmType` |
| Upstream source | [libfranka 0.18.2](https://github.com/frankarobotics/libfranka/tree/0.18.2) |
| API documentation | [libfranka 0.18.2 C++ API Reference](https://frankarobotics.github.io/libfranka/0.18.2/index.html) (the `franka::Robot` constructor takes an additional `ArmType` argument; otherwise this manual is authoritative) |
| Example languages | C++17, Python |
| Build system | CMake |

## Differences from libfranka

- The `franka::Robot` constructor **requires** a `franka::ArmType`; there is no default.
- Per-model limits (joint acceleration/jerk, torque rate, Cartesian and elbow limits) live in per-model tables inside the library, and each `Robot` uses its own limits.
- On connect, the `ArmType` is compared with the robot type reported by the controller. A mismatch throws `ArmTypeMismatchException`, and the check cannot be skipped.
- Headers are installed to `<prefix>/include/libdiana/`; application code keeps `#include <franka/robot.h>` and the `franka::` namespace.
- The joint conventions of Diana differ from Franka (for example joint 4 points in the opposite direction), so Franka poses must not be used directly.
- Diana has no Franka gripper, so there are no examples for the gripper interfaces.


## Robot Models and ArmType

The robot model is a **runtime argument**: there is no separate build or installation per model, and no patch to apply. One library can connect to robots of different models.

| Robot | C++ `ArmType` | Python `ArmType` | Example command-line argument |
|---|---|---|---|
| Diana3 | `franka::ArmType::kDiana3` | `ArmType.kDiana3` | `diana3` |
| Diana7 | `franka::ArmType::kDiana7` | `ArmType.kDiana7` | `diana7` |
| Diana7G2 | `franka::ArmType::kDiana7G2` | `ArmType.kDiana7G2` | `diana7g2` |

```cpp
#include <franka/robot.h>

franka::Robot left("192.168.1.10", franka::ArmType::kDiana3);
franka::Robot right("192.168.1.11", franka::ArmType::kDiana7);
```

```python
from pylibdiana import ArmType, Robot

left = Robot("192.168.1.10", ArmType.kDiana3)
right = Robot("192.168.1.11", ArmType.kDiana7)
```

### What `ArmType` Does

- **Selects the limits.** When `limit_rate` is enabled, the library applies the joint acceleration/jerk, torque rate, Cartesian, and elbow limits of the given model. Each `Robot` owns its limits, so one process can control robots of different models.
- **Checked on connect.** The library compares the `ArmType` with the robot type reported by the controller (the `name` of the `<robot>` element of the URDF returned by `getRobotModel()`, for example `diana7g2`; case and surrounding whitespace are ignored). A mismatch, or a URDF without a name, throws `ArmTypeMismatchException`. The check cannot be skipped, so a wrong model is always caught when connecting.
- **What it does not affect.** Joint velocity limits and the kinematic/dynamic model come from the URDF sent by the controller and do not depend on `ArmType`.
- **No default.** The old `Robot` constructor without a model was removed on purpose, so the limits of another model are never applied by accident.

### Joint Conventions and Examples

The joint conventions of Diana differ from Franka: for example joint 4 points in the opposite direction, and joint 6 of the Diana7 is opposite to that of the Diana3 and Diana7G2. **Never send Franka poses to a Diana**, and do not copy joint angles from Franka documentation.

The examples keep all model-specific poses and gains in one `ArmProfile` and reject Franka-style goals (negative joint 4). The first command-line argument of an example is the model:

```bash
./build/examples/generate_joint_position_motion diana7 <robot-hostname>
python3 pylibfranka/examples/joint_position_example.py --arm diana7 --ip <robot-ip>
```

The examples require a realtime kernel by default; add `--ignore-realtime` to switch that check off. They use slower default accelerations than upstream, and motion examples first move to the ready pose (after a confirmation).

## References

The FCI interfaces in this chapter are checked against the libfranka_for_diana source, the [libfranka 0.18.2 source](https://github.com/frankarobotics/libfranka/tree/0.18.2), and the official [`0.18.2` C++ API Reference](https://frankarobotics.github.io/libfranka/0.18.2/index.html), with emphasis on `franka::Robot`, `franka::RobotState`, `franka::Model`, and the motion and torque command types in `control_types.h`.
```{important}
Do not mix signatures or behavior descriptions from another `libfranka` version, and do not build or run Diana applications against the headers and libraries of the original libfranka (including old installs).
```
## Relationship to the Ordinary C++ SDK

The ordinary C++ SDK examples are better suited to discrete motion commands, I/O, paths, tool frames, and controller functions. FCI examples target realtime callbacks and lower-level control inputs, where the application must provide continuous targets or torques inside the control cycle.
```{attention}
FCI should not replace all ordinary SDK functionality. Use it when realtime closed-loop control, model calculations, or torque control are genuinely needed.
```
## Prerequisites

1. The control PC has a stable network connection to the controller, and the realtime control path has been validated.
2. The robot, tool, payload, collision thresholds, and workspace have passed a safety review.
3. The application callback completes within the control period and performs no blocking I/O.
4. The application has defined abnormal-stop, error-recovery, and site emergency-stop procedures.

```{note}
This documentation is based on libfranka for diana 1.0.0 and the libfranka 0.18.2 API reference. Final signatures, behavior, and availability still follow the [libfranka for diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git) headers and controller software shipped with the Diana FCI release.
```
