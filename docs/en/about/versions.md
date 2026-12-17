# Versions and Updates

## Release baseline

Lock the following items together for every release so that documentation, SDK, FCI examples, and ROS 2 packages describe the same behavior:

````{only} ros2_jazzy
```{figure} ../../_static/images/release-baseline-jazzy-en.png
:alt: Release baseline: the diana-docs tag and controller software version; for the C++ / Python SDK the Example version, SDK version, and version file; for FCI the libfranka for diana version (based on libfranka 0.18.2); for ROS 2 Humble and Jazzy the diana_ros2 source version and dependency.repos
:width: 100%
:align: center
```
````

````{only} not ros2_jazzy
```{figure} ../../_static/images/release-baseline-en.png
:alt: Release baseline: the diana-docs tag and controller software version; for the C++ / Python SDK the Example version, SDK version, and version file; for FCI the libfranka for diana version (based on libfranka 0.18.2); for ROS 2 Humble the diana_ros2 source version and dependency.repos
:width: 100%
:align: center
```
````

## Version compatibility

The manual, the examples, and the SDK each use an independent version number. The table records the combinations that have been checked:

| Manual | C++ Examples | Python Examples | SDK | FCI / ROS 2 baseline |
|---|---|---|---|---|
| 1.2.0 | 1.1.0 | 1.1.0 | 3.4.0 | FCI: libfranka for diana 1.0.0 (a fork of libfranka 0.18.2); ROS 2: `diana_ros2` Humble 0.1.2 (based on libfranka for diana 1.0.0) | <!-- no-jazzy -->
| 1.2.0 | 1.1.0 | 1.1.0 | 3.4.0 | FCI: libfranka for diana 1.0.0 (a fork of libfranka 0.18.2); ROS 2: `diana_ros2` Humble 0.1.2 and Jazzy 0.2.1 (both based on libfranka for diana 1.0.0) <!-- jazzy -->
| 1.1.1 | 1.1.0 | 1.1.0 | 3.4.0 | FCI: libfranka for diana 1.0.0 (a fork of libfranka 0.18.2); ROS 2: `diana_ros2` Humble 0.1.2 (based on libfranka for diana 1.0.0) |
| 1.1.0 | 1.1.0 | 1.1.0 | 3.4.0 | FCI: libfranka for diana 1.0.0 (a fork of libfranka 0.18.2); ROS 2: `diana_ros2` Humble 0.1.1 |
| 1.0.0 | 1.0.0 | 1.0.0 | 3.3.0 | `diana_libfranka_overlay` 1.0.0 (libfranka 0.18.2); `diana_ros2` Humble |

Each release of the software version (SDK 3.3.0, 3.4.0, and so on) includes, besides the SDK, the matching libfranka patches. `diana_libfranka_overlay` 1.0.0 is the libfranka 0.18.2 patch set for software version 3.3.0, provided per robot-model branch with the tags `v1.0.0-libfranka0.18.2-diana3`, `v1.0.0-libfranka0.18.2-diana7`, and `v1.0.0-libfranka0.18.2-diana7g2`. Starting with manual 1.1.0, FCI uses [libfranka_for_diana](https://github.com/AgileRobots-APAC/libfranka_for_diana) (libfranka for diana 1.0.0, a fork of libfranka 0.18.2): the robot model is selected at runtime through `ArmType`, and no per-model branch patches are applied any more.

Manual 1.0.0 is based on the API manual of SDK 3.3.0, and manuals 1.1.0, 1.1.1 and 1.2.0 on that of SDK 3.4.0; 1.0.0, 1.1.0 and 1.1.1 are kept as Git tags and 1.2.0 is the current version; all of them can be switched in the version selector. Examples 1.1.0 bundles SDK 3.3.0 as a submodule. When SDK 3.4.0 was checked, the interfaces used by the examples had not changed (3.4.0 only adds four tool-coordinate-system functions, and the other changes in the Python wrapper do not affect the examples), so 1.0.0 can also be used with SDK 3.4.0 by pointing `DIANA_SDK_DIR` at that SDK.

When a new SDK version is released and the examples need no change, only add that SDK version to this table and publish a manual patch release. The example version number does not need to change.

## Update history

### 1.2.0 <!-- jazzy -->

- Published the ROS 2 Jazzy chapter (Ubuntu 24.04), covering the `jazzy` branch of `diana_ros2` (tag `0.2.1`): the development setup, the quick start, and the pages of the hardware interface, example controllers, robot state broadcaster, semantic components, MoveIt 2 configuration, Gazebo simulation, and Diana Duo self-collision checking, for single-arm and dual-arm (Diana Duo) configurations. <!-- jazzy -->
- Jazzy is based on libfranka for diana 1.0.0 (the `libdiana` package): `dependency.repos` imports it as `v1.0.0` together with `diana_description` 0.2.3, the arm type is selected at runtime from `robot_type`, and one workspace serves all models. <!-- jazzy -->
- The two arms of a Diana Duo may be of different models; MoveIt loads kinematics, joint limits and planner settings per arm. <!-- jazzy -->
- The ROS 2 overview, the `diana_description` page, the version compatibility table, and the release baseline figure now cover both Humble and Jazzy. <!-- jazzy -->

### 1.1.1

- ROS 2 Humble is updated to `diana_ros2` 0.1.2: it is based on libfranka for diana 1.0.0 (the `libdiana` package), the arm type is selected at runtime from `robot_type`, one workspace serves all models, and the hardware interface reports an error when `robot_type` does not match the connected robot; `dependency.repos` imports libfranka for diana (`v1.0.0`) and `diana_description` 0.2.3.
- The Humble development setup, hardware interface, MoveIt configuration and hardware test descriptions are updated; `visualize_diana_robot.launch.py` now sets the RViz fixed frame to `world`, so the note about changing the fixed frame by hand is removed.

### 1.1.0

- Updated to the API manual of SDK 3.4.0; the changes from 3.3.0 are listed in the interface revision summary of each SDK overview.
- Added the description of the four tool-coordinate-system functions. Examples 1.1.0 has been checked to work with SDK 3.4.0.
- The C++ and Python Examples gain a 13th example, `13_sendTorque_rt` (`enableTorqueReceiver` and `sendTorque_rt` torque streaming), with a matching example page.
- The ROS 2 chapter was rechecked against the published `diana_ros2` source: Humble 0.1.1. The Jazzy packages now use the `diana_*` names, `diana_description` is imported as a separate repository (tag 0.2.1), and the chapter states that ROS 2 is based on FCI. <!-- jazzy -->
- The ROS 2 chapter was rechecked against the published `diana_ros2` source: Humble 0.1.1. `diana_description` is imported as a separate repository (tag 0.2.1), and the chapter states that ROS 2 is based on FCI. <!-- no-jazzy -->
- The FCI chapter is now based on libfranka for diana 1.0.0: the robot model is selected at runtime through `ArmType`; installation, example usage, and migration notes were updated.

### 1.0.0

- The manual uses a version number independent of the SDK; the content is based on the API manual of SDK 3.3.0.
- Chinese, English, C++, Python, FCI, and ROS 2 documentation entries are unified.

### Before 1.0.0

- Earlier content had no unified developer manual. Refer to the matching PDF documentation and release notes; they are not repeated here.
