# Quick Start

```{important}
This page starts from an already built workspace. If ROS 2, libfranka for diana, the source, or the build are not ready yet, complete the [Development Setup](development.md) first. Steps that involve a real robot are collected in the last section, "Connect to a Real Robot"; all other steps work without a robot.
```

The goal is, in order: confirm that the packages are visible, view the robot model in RViz or Gazebo, run the first example controller on mock hardware, and connect to a real robot only after all prerequisites are met.

## Confirm the Packages Are Visible

In a new terminal, source ROS 2 and the workspace, then check the Diana packages:

```bash
source /opt/ros/jazzy/setup.bash
source ~/diana_ros2_ws/install/setup.bash
ros2 pkg list | grep diana
```

The output should list these packages:

```text
diana_bringup
diana_description
diana_example_controllers
diana_gazebo_bringup
diana_gazebo_hardware
diana_hardware
diana_moveit_config
diana_msgs
diana_robot_state_broadcaster
diana_ros2
diana_selfcollision
diana_semantic_components
libdiana
```

See [Packages](packages/index.md) for what each package does.

## Model Visualization and Gazebo Simulation

All commands in this section run in simulation and do not connect to a real arm. `robot_type` must be `diana3`, `diana7`, or `diana7g2`; it defaults to `diana3` in these launch files, so set it explicitly to match your model; the commands below use `diana3` as an example, except that the model visualization and simulation examples use `diana7g2`.

### Model Visualization

```bash
ros2 launch diana_description visualize_diana.launch.py robot_type:=diana7g2
```

This starts `robot_state_publisher`, `joint_state_publisher_gui`, and RViz, so you can drag the joint sliders in RViz to inspect the model. It loads no controller, and the arm does not move by itself. See [diana_description](../diana_description.md) for the arguments and the Diana Duo usage.

```{figure} ../../../_static/images/ros2-jazzy-visualize.png
:alt: diana7g2 displayed in RViz with the Joint State Publisher window
:width: 100%

`diana7g2` in RViz (right) with the Joint State Publisher window (center) holding one slider per joint, `diana7g2_joint1` to `diana7g2_joint7`.
```

### Simulation with an Example Controller

```bash
ros2 launch diana_gazebo_bringup gazebo_diana_arm_example_controller.launch.py \
  robot_type:=diana7g2 \
  controller:=joint_impedance_example_controller
```

`controller` must be a controller declared in `<robot_type>_gazebo_controllers.yaml` of that robot type under `config/`. The launch file also offers `gz_args` (Gazebo arguments), `rviz` (whether to start RViz), and `namespace`; see [diana_gazebo_bringup](packages/diana_gazebo_bringup.md). The dependencies needed for the simulation are already installed by the `rosdep install` step of the [Development Setup](development.md).

```{raw} html
<video controls autoplay loop muted playsinline style="width:100%;max-width:100%;">
  <source src="../../_static/videos/ros2-jazzy-gazebo-example-controller.webm" type="video/webm">
</video>
```

The recording above shows the result of this command: `diana7g2` running `joint_impedance_example_controller` in Gazebo.

Press `Ctrl+C` to stop the simulation.

```{tip}
To check MoveIt planning without a robot, run `ros2 launch diana_moveit_config moveit.launch.py robot_type:=diana3 robot_ip:=192.168.10.75 use_fake_hardware:=true`; see [diana_moveit_config](packages/diana_moveit_config.md).
```

## Run the First Example Controller on Mock Hardware

`diana.example_controllers.launch.py` reads a YAML robot configuration file. Do not edit the file in the install directory; copy it first:

```bash
cp "$(ros2 pkg prefix diana_bringup)/share/diana_bringup/config/diana.config.yaml" ~/my_fake.config.yaml
```

Open `~/my_fake.config.yaml` in an editor and check the following fields of the robot entry (`ROBOT1` by default):

- `robot_type`: set it to your own model (`diana3`, `diana7`, or `diana7g2`; the default in the file is only an example);
- `use_fake_hardware`: set it to `"true"` (booleans need quotes); the default in the file is `"false"`, which connects to a real robot, so change it before launching;
- `namespace`: keep `""` so that no namespace is used.

See [diana_bringup](packages/diana_bringup.md) for the field descriptions.

### Start the Gravity Compensation Example

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
  robot_config_file:=$HOME/my_fake.config.yaml \
  controller_names:=gravity_compensation_example_controller
```

In another terminal, check the controller state:

```bash
ros2 control list_controllers
```

`joint_state_broadcaster` and `gravity_compensation_example_controller` should both be `active`. When `use_rviz` is `"true"` in the configuration file, RViz opens as well and shows the robot model. See [diana_example_controllers](packages/diana_example_controllers.md) for the prerequisites and limits of each example controller.

### Stop

Press `Ctrl+C` in the terminal running `diana.example_controllers.launch.py`. When `ros2_control_node` exits, the whole launch shuts down with it.

## Connect to a Real Robot

```{warning}
This section connects to a real robot, and the example controllers make it move or output torque. All of the following must hold before you start:

- The teach pendant has switched the arm to **Collaborative mode**, and the operating conditions in the [FCI Overview](../../fci/overview.md) are met;
- The control PC can reach the controller; see [Network Setup](../../programming/network.md);
- The workspace of the arm is free of people, workpieces, fixtures, and cables, and the emergency stop is within reach;
- You have read [Safety Boundaries](../../reference/safety.md), and you confirm the connection with commands that do not move the robot first.
```

Running on a real robot needs real-time permissions; see "Configure Real-Time Permissions" in the [Development Setup](development.md).

### Confirm the Connection First

Start only the control stack and the broadcasters, without loading a motion controller. Replace `<robot-ip>` with the actual controller address (the default address is `192.168.10.75`), set `robot_type` to your model, and turn mock hardware off explicitly:

```bash
ros2 launch diana_bringup diana.launch.py robot_type:=diana3 robot_ip:=<robot-ip> use_fake_hardware:=false
```

In another terminal, check:

```bash
ros2 control list_controllers
ros2 topic list
```

Now `joint_state_broadcaster` and `diana_robot_state_broadcaster` should be `active`. After you have confirmed that the robot state can be read, press `Ctrl+C` to stop.

### Run the Gravity Compensation Example

The gravity compensation example writes zero torque to all 7 joints. The arm hovers on its internal gravity compensation, can be pushed by hand, and does not actively hold its position. Copy and edit a configuration file first:

```bash
cp "$(ros2 pkg prefix diana_bringup)/share/diana_bringup/config/diana.config.yaml" ~/my_robot.config.yaml
```

In `~/my_robot.config.yaml`, set `robot_type` to your model, `robot_ip` to `<robot-ip>`, and `use_fake_hardware` to `"false"`. Then start:

```bash
ros2 launch diana_bringup diana.example_controllers.launch.py \
  robot_config_file:=$HOME/my_robot.config.yaml \
  controller_names:=gravity_compensation_example_controller
```

Check the controller state:

```bash
ros2 control list_controllers
```

If you set a value for `namespace` in the configuration file, specify the matching controller manager with `-c`, for example `ros2 control list_controllers -c /<namespace>/controller_manager`.

```{important}
For the first run, support the arm and the end payload, and keep a hand within reach of the emergency stop. Before running any other example that produces motion, read the matching section of [diana_example_controllers](packages/diana_example_controllers.md).
```
