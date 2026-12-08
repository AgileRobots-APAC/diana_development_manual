# FCI Examples

```{important}
Before using any FCI feature, switch the robot to **Collaborative mode** on the teach pendant. FCI cannot be used to connect to or control the robot in another mode.
```

After installing or building libfranka for diana, FCI examples have two peer entry points:

```text
FCI Examples
├── C++     examples/
└── Python  pylibfranka/examples/
```

| Language | Example source | Entry point |
|---|---|---|
| C++ | `examples/` | [C++ FCI Examples](cpp/index.md) |
| Python | `pylibfranka/examples/` | [Python FCI Examples](python/index.md) |

The model is passed as a run argument: the first command-line argument of the C++ examples, `--arm` of the Python examples, with the value `diana3`, `diana7`, or `diana7g2`; it must match the physical robot. The gripper-related upstream files (`grasp_object`, `vacuum_object`, `move_gripper.py`) were removed and are outside this guide.

(fci-initial-pose)=
## Initial Pose

Most FCI examples first use `MotionGenerator` to move the robot to a fixed initial joint configuration `q_goal`, then enter their own control callback. This is the **first real motion** of the example. The libfranka for diana examples change the upstream libfranka initial pose (kept in `ArmProfile`), and the values differ by model:

| Source | J1 | J2 | J3 | J4 | J5 | J6 | J7 |
|---|---|---|---|---|---|---|---|
| Upstream libfranka 0.18.2 | 0 | −π/4 | 0 | −3π/4 | 0 | π/2 | π/4 |
| `diana3`, `diana7g2` | 0 | −π/4 | 0 | **3π/4** | 0 | π/2 | π/4 |
| `diana7` | 0 | −π/4 | 0 | **3π/4** | 0 | **−π/2** | π/4 |

`motion_with_control` is the exception: J4 is π/2 on all three models, and the other joints match that model's row above.

Examples that first move to the initial pose:

- **C++**: `communication_test`, `async_position_control`, `generate_joint_position_motion`, `generate_joint_velocity_motion`, `generate_consecutive_motions`, `generate_elbow_motion`, `generate_cartesian_pose_motion`, `generate_cartesian_velocity_motion`, the four `*_external_control_loop` motion examples, `motion_with_control_external_control_loop`, `joint_impedance_control`, and `motion_with_control`.
- **Python**: all five examples except `print_robot_state` (`joint_position_example`, `joint_velocity_example`, `cartesian_pose_example`, `cartesian_velocity_example`, `joint_impedance_example`).

```{warning}
Joint 4 moves in the opposite direction from upstream libfranka. Do not predict the robot's initial position from Franka documentation; before running, use the table above and the selected model to confirm that the workspace, cables, and fixtures are clear.
```

```{toctree}
:hidden:

cpp/index
python/index
```
