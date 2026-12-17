# 版本与更新

## 发布基线

每次发布应锁定以下内容，确保文档、SDK、FCI 示例与 ROS 2 软件包解释的是同一份接口行为：

````{only} ros2_jazzy
```{figure} ../../_static/images/release-baseline-jazzy-zh.png
:alt: 发布基线：diana-docs tag、控制器软件版本；C++ / Python SDK 的 Example 版本、SDK 版本与 version 文件；FCI 的 libfranka for diana 版本（基于 libfranka 0.18.2）；ROS 2 Humble 和 Jazzy 的 diana_ros2 源码版本与 dependency.repos
:width: 100%
:align: center
```
````

````{only} not ros2_jazzy
```{figure} ../../_static/images/release-baseline-zh.png
:alt: 发布基线：diana-docs tag、控制器软件版本；C++ / Python SDK 的 Example 版本、SDK 版本与 version 文件；FCI 的 libfranka for diana 版本（基于 libfranka 0.18.2）；ROS 2 Humble 的 diana_ros2 源码版本与 dependency.repos
:width: 100%
:align: center
```
````

## 版本对应关系

本手册、Example 与 SDK 各自使用独立的版本号，下表记录经过核对的组合：

| 手册 | C++ Example | Python Example | SDK | FCI / ROS 2 基线 |
|---|---|---|---|---|
| 1.2.0 | 1.1.0 | 1.1.0 | 3.4.0 | FCI：libfranka for diana 1.0.0（libfranka 0.18.2 的 fork）；ROS 2：`diana_ros2` Humble 0.1.2（基于 libfranka for diana 1.0.0） | <!-- no-jazzy -->
| 1.2.0 | 1.1.0 | 1.1.0 | 3.4.0 | FCI：libfranka for diana 1.0.0（libfranka 0.18.2 的 fork）；ROS 2：`diana_ros2` Humble 0.1.2 和 Jazzy 0.2.1（均基于 libfranka for diana 1.0.0） <!-- jazzy -->
| 1.1.1 | 1.1.0 | 1.1.0 | 3.4.0 | FCI：libfranka for diana 1.0.0（libfranka 0.18.2 的 fork）；ROS 2：`diana_ros2` Humble 0.1.2（基于 libfranka for diana 1.0.0） |
| 1.1.0 | 1.1.0 | 1.1.0 | 3.4.0 | FCI：libfranka for diana 1.0.0（libfranka 0.18.2 的 fork）；ROS 2：`diana_ros2` Humble 0.1.1 |
| 1.0.0 | 1.0.0 | 1.0.0 | 3.3.0 | `diana_libfranka_overlay` 1.0.0（libfranka 0.18.2）；`diana_ros2` Humble |

软件版本（SDK 3.3.0、3.4.0 等）的每次发布，除 SDK 外还包含与之配套的 libfranka 补丁。`diana_libfranka_overlay` 1.0.0 是软件版本 3.3.0 对应的 libfranka 0.18.2 补丁，按机型分支提供，对应 tag 为 `v1.0.0-libfranka0.18.2-diana3`、`v1.0.0-libfranka0.18.2-diana7`、`v1.0.0-libfranka0.18.2-diana7g2`。从手册 1.1.0 起，FCI 改用 [libfranka_for_diana](https://github.com/AgileRobots-APAC/libfranka_for_diana)（libfranka for diana 1.0.0，libfranka 0.18.2 的 fork）：机型在运行时通过 `ArmType` 选择，不再按机型分支打补丁。

手册 1.0.0 依据 SDK 3.3.0 的 API 手册，手册 1.1.0、1.1.1 和 1.2.0 依据 SDK 3.4.0 的 API 手册；1.0.0、1.1.0 和 1.1.1 以 Git tag 保留，1.2.0 为当前版本，可在版本下拉中切换。Example 1.1.0 内置的 SDK 子模块为 3.3.0。核对 SDK 3.4.0 时，Example 使用的接口没有变化（3.4.0 只新增了四个工具坐标系接口，Python wrapper 中的其他改动不影响示例），因此 1.0.0 也可用于 SDK 3.4.0，使用时通过 `DIANA_SDK_DIR` 指定 SDK 目录。

SDK 发布新版本而 Example 无需修改时，只在本表追加该 SDK 版本并发布手册修订版，不需要同步修改 Example 的版本号。

## 更新记录

### 1.2.0 <!-- jazzy -->

- 发布 ROS 2 Jazzy 章节（Ubuntu 24.04），对应 `diana_ros2` 的 `jazzy` 分支（tag `0.2.1`）：包含开发准备、快速开始，以及硬件接口、示例控制器、机器人状态广播器、semantic components、MoveIt 2 配置、Gazebo 仿真和 Diana Duo 自碰撞检测各软件包的说明，支持单臂和双臂（Diana Duo）配置。 <!-- jazzy -->
- Jazzy 基于 libfranka for diana 1.0.0（`libdiana` 软件包）：`dependency.repos` 以 `v1.0.0` 导入它，并导入 `diana_description` 0.2.3；机型在运行时按 `robot_type` 选择，同一个工作空间可用于所有机型。 <!-- jazzy -->
- Diana Duo 的两条机械臂可以是不同型号；MoveIt 按每条臂分别加载运动学、关节限位和规划器设置。 <!-- jazzy -->
- ROS 2 概述、`diana_description` 页面、版本对应表和发布基线图现在同时覆盖 Humble 和 Jazzy。 <!-- jazzy -->

### 1.1.1

- ROS 2 Humble 更新到 `diana_ros2` 0.1.2：基于 libfranka for diana 1.0.0（`libdiana` 软件包），机型在运行时按 `robot_type` 选择，同一个工作空间可用于所有机型，`robot_type` 与所连机器人不一致时硬件接口报错；`dependency.repos` 导入 libfranka for diana（`v1.0.0`）和 `diana_description` 0.2.3。
- 更新 Humble 的开发准备、硬件接口、MoveIt 配置和硬件测试说明；`visualize_diana_robot.launch.py` 已把 RViz 固定坐标系设为 `world`，删除手动修改固定坐标系的提示。

### 1.1.0

- 更新为依据 SDK 3.4.0 的 API 手册，与 3.3.0 相比的变化见各 SDK 概述中的接口修订摘要。
- 新增四个工具坐标系接口的说明，Example 1.1.0 经核对可用于 SDK 3.4.0。
- C++ 和 Python Example 新增第 13 个示例 `13_sendTorque_rt`（`enableTorqueReceiver` 与 `sendTorque_rt` 力矩流式下发），并补充对应的示例页。
- ROS 2 章节按已发布的 `diana_ros2` 源码重新核对：Humble 0.1.1；Jazzy 的软件包改用 `diana_*` 命名，`diana_description` 作为独立仓库（tag 0.2.1）导入，并标明 ROS 2 基于 FCI。 <!-- jazzy -->
- ROS 2 章节按已发布的 `diana_ros2` 源码重新核对：Humble 0.1.1；`diana_description` 作为独立仓库（tag 0.2.1）导入，并标明 ROS 2 基于 FCI。 <!-- no-jazzy -->
- FCI 章节改为基于 libfranka for diana 1.0.0：机型在运行时通过 `ArmType` 选择，更新了安装、示例运行方式和迁移说明。

### 1.0.0

- 手册使用独立于 SDK 的版本号；内容依据 SDK 3.3.0 的 API 手册。
- 统一中文、英文、C++、Python、FCI 与 ROS 2 文档入口。

### 1.0.0 之前

- 早期的文档没有统一的开发者手册，需要参考早期对应版本的 PDF 文档和发布说明，这里不再赘述。
