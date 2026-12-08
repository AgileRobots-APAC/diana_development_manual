# 概述与版本要求

```{important}
使用任何 FCI 功能前，必须先在示教器上将机械臂切换到**协作模式**。机械臂处于其他模式时，无法通过 FCI 接口连接或控制。
```

FCI（Franka Control Interface 风格的实时控制接口）面向需要高频、低延迟控制能力的应用。Diana FCI 以 [libfranka_for_diana](https://github.com/AgileRobots-APAC/libfranka_for_diana) 为工程入口：它是上游 libfranka 0.18.2 的 fork，编译出的库叫 **libfranka for diana**（`libdiana.so`，Python 包 `pylibdiana`）。机械臂型号在运行时通过 `ArmType` 参数选择，同一个库可以连接不同型号的机械臂，同一个进程也可以同时控制多台不同型号的机械臂。它提供直连的 C++ 与 Python 示例，不依赖 ROS2。

## 适用范围

- 固定周期外部控制器。
- 关节位置、关节速度、笛卡尔位姿、笛卡尔速度控制。
- 基于模型项、雅可比和外力估计的力矩控制。
- 需要读取实时状态、动力学模型和控制反馈的高级应用。

## 发布基线

排查实时控制问题或发布应用时，应将以下组件作为一组记录：

::::{div} release-baseline-chain
:::{div} release-baseline-step
<span class="release-baseline-index">01</span>
<div><strong>控制器软件版本与机型</strong><small>控制器能力及实际使用的 Diana 机型</small></div>
:::
:::{div} release-baseline-step
<span class="release-baseline-index">02</span>
<div><strong>libfranka for diana 版本</strong><small>例如 <code>1.0.0</code>（deb 包、源码 tag 或提交号）</small></div>
:::
:::{div} release-baseline-step
<span class="release-baseline-index">03</span>
<div><strong>应用传入的 <code>ArmType</code></strong><small><code>kDiana3</code>、<code>kDiana7</code> 或 <code>kDiana7G2</code>，需与现场机械臂一致</small></div>
:::
:::{div} release-baseline-step
<span class="release-baseline-index">04</span>
<div><strong>本手册的发布 tag</strong><small>与上述组件对应的文档版本</small></div>
:::
::::

## 版本与工程

| 项目 | 内容 |
|---|---|
| 工程仓库 | [libfranka_for_diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git) |
| 编译出的库 | libfranka for diana 1.0.0：`libdiana.so`（SOVERSION `1.0`）、CMake 包 `Diana`（目标 `Diana::Diana`）、Debian 包 `libdiana`、Python 包 `pylibdiana` |
| 上游基线 | libfranka 0.18.2（Franka Robotics GmbH，Apache-2.0），协议实现与运动学/动力学模型保持不变 |
| 支持机型 | Diana3、Diana7、Diana7G2，运行时通过 `franka::ArmType` 选择 |
| 上游源码 | [libfranka 0.18.2](https://github.com/frankarobotics/libfranka/tree/0.18.2) |
| API 文档 | [libfranka 0.18.2 C++ API Reference](https://frankarobotics.github.io/libfranka/0.18.2/index.html)（`franka::Robot` 的构造函数多一个 `ArmType` 参数，其余以本手册为准） |
| 示例语言 | C++17、Python |
| 构建系统 | CMake |

## 与 libfranka 的差异

- `franka::Robot` 构造函数**必须**传入 `franka::ArmType`，没有默认值。
- 各机型的限速（关节加速度/加加速度、力矩变化率、笛卡尔和肘部限制）放在库内按机型划分的表中，每个 `Robot` 使用自己的限速。
- 连接时会把 `ArmType` 与控制器报告的机型比较，不一致会抛出 `ArmTypeMismatchException`，且不能跳过。
- 头文件安装在 `<prefix>/include/libdiana/`，代码里仍使用 `#include <franka/robot.h>` 和 `franka::` 命名空间。
- Diana 的关节约定与 Franka 不同（例如关节 4 方向相反），不能直接使用 Franka 的位姿。
- Diana 没有 Franka 夹爪，因此不提供夹爪相关接口的示例。


## 机型与 ArmType

机械臂型号是**运行时参数**：不需要为每个型号单独构建或安装，也不需要打补丁。同一个库可以连接不同型号的机械臂。

| 机械臂 | C++ `ArmType` | Python `ArmType` | 示例命令行参数 |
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

### `ArmType` 的作用

- **选择限速。** 启用 `limit_rate` 时，库按 `ArmType` 使用对应机型的关节加速度/加加速度、力矩变化率、笛卡尔和肘部限制。每个 `Robot` 使用自己的限速，所以一个进程可以同时控制不同型号的机械臂。
- **连接时校验。** 库把传入的 `ArmType` 与控制器报告的机型（`getRobotModel()` 返回的 URDF 中 `<robot>` 元素的 `name`，例如 `diana7g2`，忽略大小写和首尾空白）比较。不一致，或 URDF 没有名字，都会抛出 `ArmTypeMismatchException`。这个检查不能跳过，所以传错机型总会在连接时被发现。
- **不影响的部分。** 关节速度限制和运动学/动力学模型来自控制器发送的 URDF，不依赖 `ArmType`。
- **没有默认值。** 旧的不带机型的 `Robot` 构造函数被有意删除，避免误用其他机型的限速。

### 关节约定与示例

Diana 的关节约定与 Franka 不同，例如关节 4 方向相反，Diana7 的关节 6 也与 Diana3、Diana7G2 相反。**不要向 Diana 发送 Franka 的位姿**，也不要把 Franka 文档里的关节角直接搬过来。

示例把各机型相关的位姿和增益集中在一个 `ArmProfile` 中，并拒绝 Franka 风格的目标（关节 4 为负）。示例的第一个命令行参数是机型：

```bash
./build/examples/generate_joint_position_motion diana7 <robot-hostname>
python3 pylibfranka/examples/joint_position_example.py --arm diana7 --ip <robot-ip>
```

示例默认要求实时内核，加 `--ignore-realtime` 可以关闭这个检查。示例默认使用比上游更慢的加速度，运动类示例会先（在确认后）移动到 ready 姿态。

## 参考依据

FCI 章节的接口原型按 libfranka_for_diana 源码、[libfranka 0.18.2 源码](https://github.com/frankarobotics/libfranka/tree/0.18.2)和官方 [`0.18.2` C++ API Reference](https://frankarobotics.github.io/libfranka/0.18.2/index.html) 核对，重点覆盖 `franka::Robot`、`franka::RobotState`、`franka::Model` 和 `control_types.h` 中的运动/力矩命令类型。
```{important}
不要混用其他 `libfranka` 版本的函数签名或行为说明；也不要用原版 libfranka（含旧版）的头文件和动态库编译、运行 Diana 应用。
```
## 与普通 C++ SDK 的关系

普通 C++ SDK 示例更适合离散运动指令、I/O、路径、工具坐标系和控制器功能调用。FCI 示例面向实时回调和更底层的控制输入，应用需要在控制周期内连续提供目标或力矩。

```{attention}
FCI 不应直接替代普通 SDK 的所有功能。只有在确实需要实时闭环、模型计算或力矩控制时，才建议使用 FCI。
```
## 使用前提

1. 控制 PC 与控制柜网络稳定，且实时控制链路已验证。
2. 机器人、工具、负载、碰撞阈值和工作空间已完成安全评估。
3. 应用回调计算可在控制周期内完成，不做阻塞 I/O。
4. 具备异常停止、错误恢复和现场急停策略。

```{note}
当前文档按 libfranka for diana 1.0.0 和 libfranka 0.18.2 API Reference 整理。最终接口签名、行为和可用性仍以随 Diana FCI 发布的 [libfranka for diana](https://github.com/AgileRobots-APAC/libfranka_for_diana.git) 头文件和控制器软件版本为准。
```
