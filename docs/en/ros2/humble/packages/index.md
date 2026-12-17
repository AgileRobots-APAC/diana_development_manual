# Packages

`diana_ros2` Humble ([diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git), branch `humble`) consists of the packages below; `diana_description` is an external package imported through `dependency.repos`. Each package has its own page; look it up by package name.

## Package List

| Package | Version | Purpose |
| --- | --- | --- |
| `diana_ros2` | 0.1.2 | Meta package that organizes the other Diana ROS 2 packages |
| [`diana_description`](../../diana_description.md) | tag `0.2.3` (pinned by `dependency.repos`) | Robot description, meshes, and RViz configuration; an external package that does not ship with the source and is imported through `dependency.repos` |
| [`diana_bringup`](diana_bringup.md) | 2.7.0 | `ros2_control` launch files and runtime configuration |
| [`diana_example_controllers`](diana_example_controllers.md) | 2.7.0 | Example controllers |
| [`diana_hardware`](diana_hardware.md) | 2.7.0 | libfranka for diana-based `ros2_control` hardware interface |
| [`diana_moveit_config`](diana_moveit_config.md) | 2.7.0 | MoveIt 2 planning configuration and launch files |
| [`diana_gazebo_bringup`](diana_gazebo_bringup.md), [`diana_gazebo_hardware`](diana_gazebo_bringup.md) | 2.7.0 | Gazebo launch files, simulation worlds, and the simulated hardware plugin |
| `diana_gripper` | 2.7.0 | Not supported. A leftover package inherited from franka_ros2 that contains only a build skeleton (`CMakeLists.txt`, `package.xml`, and an empty `__init__.py`) and no functionality; see [Gripper Is Not Supported](../../overview.md) |
| [`diana_msgs`](diana_msgs.md) | 2.5.0 | Diana-specific messages, services, and actions |
| [`diana_robot_state_broadcaster`](diana_robot_state_broadcaster.md) | 2.7.0 | Robot state broadcaster |
| [`diana_semantic_components`](diana_semantic_components.md) | 2.7.0 | Semantic components that give controllers access to state and command interfaces |

The versions are taken from the `package.xml` of each package; the version of `diana_description` is the tag pinned by `dependency.repos`. `diana_gazebo_bringup` and `diana_gazebo_hardware` are located under the `diana_gazebo/` directory of the source tree, not at the top level.

## Package Dependencies

```{figure} ../../../../_static/images/ros2-humble-package-deps-en.png
:alt: Dependencies between the Diana ROS 2 Humble packages
:width: 80%

Dependencies between the packages, based on the `package.xml` of each package (test dependencies excluded). Arrows point from the dependent package to the package it depends on. The metapackage `diana_ros2` is not drawn.
```

```{toctree}
:hidden:
:maxdepth: 1

diana_bringup
diana_example_controllers
diana_moveit_config
diana_gazebo_bringup
diana_hardware
diana_msgs
diana_robot_state_broadcaster
diana_semantic_components
```
