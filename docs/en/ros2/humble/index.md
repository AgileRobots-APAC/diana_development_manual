# diana_ros2: Humble

This section describes `diana_ros2`, the ROS 2 Humble package set for Diana robots: the `ros2_control` hardware interface, example controllers, the robot state broadcaster, the MoveIt 2 configuration, and Gazebo simulation, for the Diana3, Diana7, and Diana7G2 single arms. This chapter covers the `humble` branch (tag `0.1.2`) of the source [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2.git); the robot description `diana_description` is an external package imported through `dependency.repos` in the source. The packages follow the structure of franka_ros2 and adapt the robot description, MoveIt configuration, and Gazebo launch files to Diana.

```{important}
`diana_ros2` Humble targets **Ubuntu 22.04 and ROS 2 Humble**. Humble and Jazzy use different sources and dependencies, and differ in some packages; do not mix their commands or workspaces. See [Overview and Distribution Selection](../overview.md). <!-- jazzy -->
`diana_ros2` Humble targets **Ubuntu 22.04 and ROS 2 Humble**. <!-- no-jazzy -->
```

```{warning}
`diana_hardware` connects to the robot through libfranka for diana (FCI). Before connecting to a real robot, meet the same prerequisites as in the [FCI chapter](../../fci/overview.md): the teach pendant is in Collaborative mode, FCI is enabled, and the control PC can reach the controller (see [Network Setup](../../programming/network.md)). Any operation that moves the robot or applies torque also requires the on-site checks in [Safety Notes](../../reference/safety.md).
```

## Reading Order

1. Read [Development Setup](development.md) to check the version requirements and set up ROS 2, the source and dependencies, the build, and realtime permissions.
2. Follow [Quick Start](quick_start.md) to verify model visualization, simulation, and the first example controller.
3. The interfaces, parameters, and usage of each package are in [Packages](packages/index.md); the example controllers are in [diana_example_controllers](packages/diana_example_controllers.md).

```{toctree}
:hidden:
:maxdepth: 1

development
quick_start
packages/index
```
