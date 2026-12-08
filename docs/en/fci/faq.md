# FAQ: Common Issues and Solutions

```{important}
Before using any FCI feature, switch the robot to **Collaborative mode** on the teach pendant. FCI cannot be used to connect to or control the robot in another mode.
```

This page collects common FCI issues. Entries are grouped by topic and collapsed by default so the page stays easy to scan.

## Robot Model and Installation

::::{dropdown} Q: An example prints `Unknown arm type` or only prints its usage and exits
:class-container: api-example-block

**Symptom**

- The example prints `Usage: <program> <arm-type> <robot-hostname> ...`.
- Or it reports `Unknown arm type '...'. Use one of: diana3, diana7, diana7g2`.

**Possible Cause**

- The model argument is missing, or it was placed after the IP.
- The model name is misspelled. In the C++ examples the first argument is the model; the Python examples use `--arm`.

**Fix**

1. C++: `./build/examples/echo_robot_state diana7 <robot-ip>`.
2. Python: `python3 pylibfranka/examples/print_robot_state.py --arm diana7 --ip <robot-ip>`.
3. The model must be one of `diana3`, `diana7`, `diana7g2` (lower case).

**Safety Note**

- The model must match the physical robot. Do not pick an arbitrary model just to make the command pass.

::::

::::{dropdown} Q: What should I do when connecting throws `ArmTypeMismatchException`?
:class-container: api-example-block

**Symptom**

- Creating `franka::Robot` (or the Python `Robot`) throws `ArmTypeMismatchException`.

**Possible Cause**

- The `ArmType` you passed differs from the robot type reported by the controller. The library compares it with the `name` of the `<robot>` element of the controller's URDF (for example `diana7g2`), ignoring case and surrounding whitespace.
- The URDF returned by the controller has no robot name, which also throws this exception.

**Fix**

1. Confirm the model of the physical robot on the teach pendant or the robot nameplate.
2. Change the model in the application or example to the matching `ArmType`.
3. If the error persists although the model is correct, check the controller software version and contact support.

**Safety Note**

- This check cannot be skipped and should not be bypassed: limits and joint conventions differ between models, and a wrong model can cause limit violations or unexpected motion.

::::

::::{dropdown} Q: CMake cannot find `Diana`, or the application links against an old libfranka
:class-container: api-example-block

**Symptom**

- `find_package(Diana REQUIRED)` does not find the package.
- With `find_package(Franka)` still in use, the `franka::Robot` constructor reports mismatched arguments.
- At runtime `libfranka.so` is loaded instead of `libdiana.so`.

**Possible Cause**

- libfranka for diana is not installed, or its install prefix is not on the CMake search path.
- The application still uses the CMake configuration of the old libfranka, or was not rebuilt.

**Fix**

1. Install libfranka for diana (deb package, or `cmake --install` from source), then run `sudo ldconfig`.
2. Change CMake to `find_package(Diana REQUIRED)` and `Diana::Diana`, and pass an `ArmType` to `Robot`.
3. Rebuild the application and check with `ldd <program> | grep -iE "franka|diana"` that it links `libdiana.so`.
4. For other ways to deal with the old libfranka, see [Development Preparation](development.md).

**Safety Note**

- Binaries built against an old libfranka must not be reused; they do not contain the per-model limits.

::::

::::{dropdown} Q: The example paths in the documentation do not match the local tree
:class-container: api-example-block

**Symptom**

- The documentation points to `examples/xxx.cpp`, but the local file names differ.
- An entry in the example overview has no matching source file locally.

**Possible Cause**

- The repository version does not match the documentation.
- The gripper-related examples (`grasp_object`, `vacuum_object`, `move_gripper.py`) were removed, because Diana has no Franka gripper.

**Fix**

1. Check which libfranka for diana version this documentation matches and check out the corresponding tag if needed.
2. Use the actual contents of `examples/` and `pylibfranka/examples/` in the repository as the source of truth.

**Safety Note**

- The guide covers the supported Diana FCI example set, not every upstream `libfranka` example.

::::

## Build and Dependencies

::::{dropdown} Q: `ensurepip is not available` when creating a Python virtual environment
:class-container: api-example-block

**Symptom**

```text
The virtual environment was not created successfully because ensurepip is not available.
```

**Possible Cause**

- The Debian/Ubuntu `python3-venv` package for the active Python version is missing.

**Fix**

1. Install the matching `python3-venv` package.
2. Remove the incomplete `.venv` directory in the documentation repository.
3. Recreate the virtual environment and install dependencies.

**Safety Note**

- Only remove the incomplete `.venv` under this repository. Do not clean system Python directories.

::::

## Realtime Network and System

::::{dropdown} Q: Communication quality is unstable in `communication_test`
:class-container: api-example-block

**Symptom**

- Control command success rate is low.
- Lost control cycles increase.
- Network or realtime exceptions appear during control.

**Possible Cause**

- Realtime system configuration is incomplete.
- NIC, IRQ affinity, CPU scheduling, or power-saving settings affect the control cycle.
- The network link has problems such as a switch in the path, a non-direct connection, the cable, or the IP configuration.

**Fix**

1. Check realtime kernel, permissions, and scheduling setup.
2. Verify that the link between the application machine and the controller is stable; prefer a direct or deterministic network link.
3. Run read-only examples first to confirm stable state reading.
4. Run `communication_test` only after safety checks are complete.

**Safety Note**

- `communication_test` is not read-only. It moves to an initial pose and enters a zero-torque control session.

::::

::::{dropdown} Q: Can `echo_robot_state` replace `communication_test` for realtime-control quality checks?
:class-container: api-example-block

**Symptom**

- `echo_robot_state` prints robot state successfully, but control examples still report communication or realtime errors.

**Possible Cause**

- `echo_robot_state` only reads state and does not send motion or torque commands.
- A stable read-only link does not prove that the 1 kHz control read/write loop satisfies realtime requirements.

**Fix**

1. Use `echo_robot_state` to confirm basic connection and state reading.
2. Check the realtime network and system configuration.
3. After the safety conditions are met, use `communication_test` to evaluate the control read/write communication quality.

**Safety Note**

- Do not run motion or torque-control examples just because a read-only example works.

::::

## Running Examples Safely

::::{dropdown} Q: Which FCI examples are read-only?
:class-container: api-example-block

**Symptom**

- You need a safe connectivity check before running motion or torque examples.

**Possible Cause**

- FCI examples include read-only state access, motion generation, external control loops, and torque control.

**Fix**

1. Use `echo_robot_state` for continuous state reading.
2. Use `print_joint_poses` for one-shot state reading and model pose computation.
3. Treat all other FCI examples as motion or torque-control examples unless documented otherwise.

**Safety Note**

- For non-read-only examples, confirm E-stop, workspace clearance, load, collision thresholds, and recovery path before running.

::::

::::{dropdown} Q: What is the difference between Python FCI examples and ordinary Diana Python SDK examples?
:class-container: api-example-block

**Symptom**

- The documentation contains both ordinary Python SDK examples and Python FCI examples, with different interface names.

**Possible Cause**

- Python FCI examples use `pylibdiana` (the installed package name) and live under `pylibfranka/examples/`.
- Ordinary Diana Python SDK examples use the Diana SDK Python wrapper and are a different API family.

**Fix**

1. Check the current chapter title: Python examples in the FCI chapter use `pylibdiana`.
2. Follow the paths and interfaces listed in the Python FCI overview.
3. Do not apply ordinary Python SDK interface names directly to FCI examples.

**Safety Note**

- C++ FCI and Python FCI examples that enter motion or torque control both require real-robot safety checks.

::::
