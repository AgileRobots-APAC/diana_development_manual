# 快速开始（Linux）

```{important}
使用任何 FCI 功能前，必须先在示教器上将机械臂切换到**协作模式**。机械臂处于其他模式时，无法通过 FCI 接口连接或控制。
```

目标是在 Linux 上安装 libfranka for diana，运行一个只读示例读取机器人状态，并了解自己的应用如何连接机械臂。

## 1. 选择安装方式

| 场景 | 方式 |
|---|---|
| 在自己的应用中使用 FCI | 安装 deb 包（方式 A） |
| 只运行或改写示例、修改库本身 | 从源码构建（方式 B） |

先按[开发准备](development.md)完成依赖、控制器 FCI 状态和网络配置。

### 方式 A：安装 deb 包

libfranka for diana 的 deb 包由仓库的 GitHub Actions 工作流 `Build the libdiana Debian Package` 手动构建，产物（`libdiana_<版本>_<架构>.deb`）在该工作流运行结果的 Artifacts 中。安装：

```bash
sudo apt install ./libdiana_1.0.0_amd64.deb
```

deb 包与旧的 `libfranka`、`ros-*-libfranka` 包冲突，apt 会提示先卸载；详见[开发准备](development.md)中关于旧 libfranka 的说明。deb 包安装在 `/usr` 下：库在 `/usr/lib/`，头文件在 `/usr/include/libdiana/`，示例程序在 `/usr/bin/libdiana-examples/`。

### 方式 B：从源码构建

```bash
git clone https://github.com/AgileRobots-APAC/libfranka_for_diana.git
cd libfranka_for_diana
cmake -S . -B build -DBUILD_EXAMPLES=ON
cmake --build build
```

C++ 示例可执行文件在 `build/examples/`。

## 2. 最小只读验证

先运行不发送运动目标的状态读取。**第一个参数是机型**（`diana3`、`diana7` 或 `diana7g2`），第二个参数是机器人 IP，请替换为现场实际值：

```bash
./build/examples/echo_robot_state diana7 192.168.10.75
```

机型必须与现场机械臂一致：连接时库会与控制器报告的机型比较，不一致会抛出 `ArmTypeMismatchException`。

示例默认要求实时内核。只想读状态、暂时没有实时内核时，可在命令行任意位置加 `--ignore-realtime`：

```bash
./build/examples/echo_robot_state diana7 192.168.10.75 --ignore-realtime
```

`communication_test` 不是只读检查：它会先移动到初始姿态，再开启力矩控制会话并发送零力矩。因此只能在现场安全条件已满足后运行。

## 3. 在自己的应用中使用

CMake：

```cmake
find_package(Diana REQUIRED)
target_link_libraries(my_app PRIVATE Diana::Diana)
```

C++ 代码里的 `#include <franka/robot.h>` 和 `franka::` 命名空间保持不变，但构造 `Robot` 时必须传入机型：

```cpp
#include <franka/robot.h>

franka::Robot robot("192.168.10.75", franka::ArmType::kDiana7);
```

同一个进程可以同时控制不同型号的机械臂：

```cpp
franka::Robot left("192.168.10.75", franka::ArmType::kDiana3);
franka::Robot right("192.168.10.76", franka::ArmType::kDiana7);
```

从旧 libfranka 或 overlay 迁移的步骤见[开发准备](development.md)。

## 4. 连接生命周期

```text
确认机器人进入 FCI 运行条件 → 创建 Robot 连接（校验机型）
    → 读取状态或进入控制回调 → 正常结束控制循环 → 释放连接资源
```
控制回调失败通常与超时、目标不连续、限位、网络抖动或控制模式不匹配有关。进入实时控制前，应完成网络和系统实时性配置。

```{warning}
编译成功或只读示例成功不代表现场可以运动。运行任何会发送位置、速度或力矩命令的示例前，必须确认人员净空、夹具、工件、线缆、速度、力矩、急停和退出路径。Diana 的关节约定与 Franka 不同（例如关节 4 方向相反），不要向 Diana 发送 Franka 的位姿。
```

## 5. Python 接口（可选）

在 `libfranka_for_diana` 仓库根目录安装，Python 包名和导入名都是 `pylibdiana`：

```bash
pip3 install .
```

```python
from pylibdiana import ArmType, Robot

robot = Robot("192.168.10.75", ArmType.kDiana7)
```

示例运行方式：

```bash
python3 pylibfranka/examples/print_robot_state.py --arm diana7 --ip 192.168.10.75
```

```{attention}
Python 编译默认不编译 C++ 示例；编译成功后可以通过 `python3` 运行程序。需要先安装 numpy；离线环境可使用 `pip3 install . --no-build-isolation`。
```
