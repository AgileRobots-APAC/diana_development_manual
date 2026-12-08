# FAQ：常见问题与解决方案

```{important}
使用任何 FCI 功能前，必须先在示教器上将机械臂切换到**协作模式**。机械臂处于其他模式时，无法通过 FCI 接口连接或控制。
```

本页用于沉淀 FCI 使用过程中的常见问题。FAQ 按主题分组，每条问题默认折叠，便于快速浏览。

## 机型与安装

::::{dropdown} Q：运行示例提示 `Unknown arm type`，或只打印用法后退出？
:class-container: api-example-block

**现象**

- 示例输出 `Usage: <程序> <arm-type> <robot-hostname> ...`。
- 或提示 `Unknown arm type '...'. Use one of: diana3, diana7, diana7g2`。

**可能原因**

- 没有传入机型参数，或把机型写在了 IP 之后。
- 机型名拼写不对。C++ 示例的第一个参数是机型，Python 示例使用 `--arm`。

**处理步骤**

1. C++：`./build/examples/echo_robot_state diana7 <robot-ip>`。
2. Python：`python3 pylibfranka/examples/print_robot_state.py --arm diana7 --ip <robot-ip>`。
3. 机型只能是 `diana3`、`diana7`、`diana7g2`（小写）。

**安全提醒**

- 机型必须与现场机械臂一致。不要为了让命令通过而随便选一个机型。

::::

::::{dropdown} Q：连接时抛出 `ArmTypeMismatchException` 怎么办？
:class-container: api-example-block

**现象**

- 创建 `franka::Robot`（或 Python 的 `Robot`）时抛出 `ArmTypeMismatchException`。

**可能原因**

- 传入的 `ArmType` 与控制器报告的机型不一致。库把它与控制器 URDF 中 `<robot>` 元素的 `name`（例如 `diana7g2`）比较，忽略大小写和首尾空白。
- 控制器返回的 URDF 没有机型名称，这种情况同样会抛出该异常。

**处理步骤**

1. 在示教器或机器人铭牌上确认现场机械臂的型号。
2. 把应用或示例中的机型改为对应的 `ArmType`。
3. 型号确认无误仍然报错时，检查控制器软件版本，并联系支持人员。

**安全提醒**

- 这个检查不能跳过，也不应绕过：不同机型的限速和关节约定不同，错误的机型可能导致越限或意外运动。

::::

::::{dropdown} Q：编译应用时找不到 `Diana`，或链接到了旧的 libfranka？
:class-container: api-example-block

**现象**

- `find_package(Diana REQUIRED)` 找不到包。
- 仍然使用 `find_package(Franka)` 时，`franka::Robot` 构造函数提示参数不匹配。
- 运行时加载了 `libfranka.so` 而不是 `libdiana.so`。

**可能原因**

- 还没有安装 libfranka for diana，或安装前缀不在 CMake 的搜索路径中。
- 应用仍然使用旧 libfranka 的 CMake 配置，或没有重新编译。

**处理步骤**

1. 安装 libfranka for diana（deb 包，或源码 `cmake --install`），然后执行 `sudo ldconfig`。
2. 把 CMake 改为 `find_package(Diana REQUIRED)` 和 `Diana::Diana`，并给 `Robot` 传入 `ArmType`。
3. 重新编译应用，用 `ldd <程序> | grep -iE "franka|diana"` 确认链接的是 `libdiana.so`。
4. 其他处理旧 libfranka 的方法见[开发准备](development.md)。

**安全提醒**

- 针对旧 libfranka 编译的程序不能直接复用，其中没有各机型的限速。

::::

::::{dropdown} Q：文档中的示例路径和本地路径对不上怎么办？
:class-container: api-example-block

**现象**

- 文档写的是 `examples/xxx.cpp`，本地文件名不一致。
- 示例总览里有的条目，本地没有对应源文件。

**可能原因**

- 仓库版本与文档版本不一致。
- 夹爪相关示例（`grasp_object`、`vacuum_object`、`move_gripper.py`）已删除，Diana 没有 Franka 夹爪。

**处理步骤**

1. 确认当前文档对应的 libfranka for diana 版本，必要时检出对应的 tag。
2. 以仓库中 `examples/` 和 `pylibfranka/examples/` 的实际内容为准。

**安全提醒**

- 示例清单只代表文档支持范围，不代表所有 libfranka 官方示例都适用于当前机器人。

::::

## 编译与依赖

::::{dropdown} Q：创建 Python 虚拟环境时报 `ensurepip is not available` 怎么办？
:class-container: api-example-block

**现象**

```text
The virtual environment was not created successfully because ensurepip is not available.
```

**可能原因**

- Debian/Ubuntu 系统缺少 `python3-venv` 包。

**处理步骤**

1. 安装当前 Python 版本对应的 `python3-venv`。
2. 删除未创建完整的 `.venv` 目录。
3. 重新创建虚拟环境并安装依赖。

**安全提醒**

- 只删除当前文档仓库下未创建完整的 `.venv`，不要清理系统 Python 目录。

::::

## 实时网络与系统

::::{dropdown} Q：通信测试成功率不稳定，应该先看哪里？
:class-container: api-example-block

**现象**

- `communication_test` 输出控制通信成功率偏低。
- 丢失周期数量上升。
- 控制过程中偶发网络或实时性相关异常。

**可能原因**

- 应用机没有完成实时系统配置。
- 网卡、中断亲和性、CPU 调度或省电策略影响控制周期。
- 网络链路存在交换机、非直连、网线或 IP 配置问题。

**处理步骤**

1. 先确认实时内核、用户权限和调度策略配置。
2. 确认应用机与控制器网络链路稳定，优先使用直连或确定性网络环境。
3. 运行只读示例确认状态读取稳定。
4. 在完成安全确认后，再运行 `communication_test`。

**安全提醒**

- `communication_test` 不是只读示例，会先运动到初始姿态并进入零力矩控制会话。

::::

::::{dropdown} Q：能不能用 `echo_robot_state` 代替 `communication_test` 判断实时控制质量？
:class-container: api-example-block

**现象**

- `echo_robot_state` 能正常打印状态，但控制示例仍然报通信或实时相关错误。

**可能原因**

- `echo_robot_state` 只读状态，不发送运动或力矩命令。
- 只读链路正常不等于 1 kHz 控制读写链路满足要求。

**处理步骤**

1. 用 `echo_robot_state` 确认基础连接和状态读取。
2. 用实时网络配置检查系统实时性。
3. 在安全条件满足后，用 `communication_test` 评估控制读写通信质量。

**安全提醒**

- 不要因为只读示例正常，就直接运行运动或力矩控制示例。

::::

## 示例运行与安全

::::{dropdown} Q：哪些 FCI examples 是只读的？
:class-container: api-example-block

**现象**

- 需要先找不发送运动或力矩命令的示例验证连接。

**可能原因**

- FCI 示例既包含状态读取，也包含运动生成、外部控制循环和力矩控制。

**处理步骤**

1. 优先使用 `echo_robot_state` 做连续状态读取。
2. 使用 `print_joint_poses` 做一次状态读取和模型位姿计算。
3. 其他 C++ / Python FCI 示例默认按运动或力矩示例处理。

**安全提醒**

- 除只读示例外，运行前必须完成急停、净空、负载、碰撞阈值和退出路径确认。

::::

::::{dropdown} Q：Python FCI 示例和普通 Diana Python SDK 示例有什么区别？
:class-container: api-example-block

**现象**

- 文档里同时有普通 Python SDK 示例和 Python FCI 示例，接口名不一致。

**可能原因**

- Python FCI 示例使用 `pylibdiana`（安装后的包名），路径位于 `pylibfranka/examples/`。
- 普通 Diana Python SDK 示例使用的是 Diana SDK Python 封装，属于另一套接口。

**处理步骤**

1. 看当前章节标题：FCI 章节中的 Python 示例使用 `pylibdiana`。
2. 按 FCI Python 示例总览中的路径和接口运行。
3. 不要把普通 Python SDK 的接口名直接套到 FCI 示例中。

**安全提醒**

- 无论 C++ FCI 还是 Python FCI，只要进入运动或力矩控制，都需要按真机控制示例处理。

::::
