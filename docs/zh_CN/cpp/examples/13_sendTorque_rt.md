# 13 SendTorque 实时下发

本示例演示力矩流式下发：先调用 `enableTorqueReceiver` 打开实时力矩接收，再以 50 ms 周期调用 `sendTorque_rt`，向 7 个关节连续下发零力矩，持续 50 秒（共 1000 次）。默认 dry-run；传入 `--run` 后才会上使能并下发。

```bash
./build/bin/13_sendTorque_rt --model diana7 --ip 192.168.10.75
./build/bin/13_sendTorque_rt --model diana7 --ip 192.168.10.75 --run
```

| API | 用途 |
|---|---|
| `releaseBrake` / `holdBrake` | 下发前松闸，结束或报错时抱闸 |
| `enableTorqueReceiver` | 打开或关闭实时力矩接收 |
| `sendTorque_rt` | 周期性下发 7 个关节的力矩，每条命令有效 `0.05` s |
| `stop` | 循环结束或报错时停止 |

```{warning}
零力矩表示不额外施加关节力矩，本示例不做位置保持，机械臂可能被外力推动或发生漂移。运行前确认机械臂周围无人、无障碍物，并将急停放在手边。本示例要求 7 轴机械臂（如 `diana7`），关节数不是 7 时程序退出。
```

```{attention}
普通 Linux 不保证硬实时，本例用于理解接口模式，不能直接作为生产级实时力矩控制器。可修改源码中的 `torque` 数组来尝试自定义力矩。
```

## Example 调用流程

连接/校验 `--model` → 关节数必须为 7 → 打印计划，dry-run 时退出 → `releaseBrake` 后等待 2 秒 → `enableTorqueReceiver(true)` → 每 50 ms 调用一次 `sendTorque_rt`（零力矩，有效时间 0.05 s），共 1000 次，任一次失败即退出循环 → `enableTorqueReceiver(false)` → `stop` → `holdBrake` → 释放连接。

无论循环是否失败，都会关闭力矩接收并停止、抱闸。

### 关键源码片段

```cpp
constexpr int kTorqueDof = 7;
constexpr double kTorqueHoldSeconds = 0.05;

enableTorqueReceiver(true, ip);

double torque[kTorqueDof] = {0.0};
int send_ret = 0;
for (int i = 0; i < kSendCycleCount && send_ret >= 0; ++i) {
    send_ret = sendTorque_rt(torque, kTorqueHoldSeconds, ip);
    std::this_thread::sleep_for(std::chrono::milliseconds(kSendPeriodMilliseconds));
}

// 即使发送失败，也要退出力矩模式并保护机械臂。
enableTorqueReceiver(false, ip);
stop(ip);
holdBrake(ip);
```

## 逐项 API 用法与调用案例

### `enableTorqueReceiver`

````{container} api-example-block

| 函数 | 原型 | 返回值 |
| --- | --- | --- |
| `enableTorqueReceiver` | `int enableTorqueReceiver(bool bEnable, const char *strIpAddress = "")` | `0` 表示成功，`-1` 表示失败。 |

| 参数 | 方向/类型 | 含义 |
| --- | --- | --- |
| `bEnable` | 输入，`bool` | `true` 打开实时力矩接收，`false` 关闭。 |
| `strIpAddress` | 输入，`const char*`，默认 `""` | 机械臂 IP；为空时仅适合单臂连接场景。 |

下发力矩前必须先打开接收；结束后（包括下发失败时）应关闭。打开失败时本例直接 `stop` 并抱闸，不进入下发循环。

```{rubric} 调用案例
```

```cpp
int ret = enableTorqueReceiver(true, "192.168.10.75");
if (ret < 0) {
    printf("enableTorqueReceiver failed! Return value = %d\n", ret);
}
```

````

### `sendTorque_rt`

````{container} api-example-block

| 函数 | 原型 | 返回值 |
| --- | --- | --- |
| `sendTorque_rt` | `int sendTorque_rt(double *torque, double t, const char *strIpAddress = "")` | `0` 表示成功，小于 `0` 表示失败并返回错误码。 |

| 参数 | 方向/类型 | 含义 |
| --- | --- | --- |
| `torque` | 输入，`double[7]` | 各关节的力矩值，长度为关节数 7。本例全部为 `0.0`。 |
| `t` | 输入，`double` | 这条命令的持续时间，单位 s。本例传 `0.05`，与 50 ms 的下发周期一致。 |
| `strIpAddress` | 输入，`const char*`，默认 `""` | 机械臂 IP；为空时仅适合单臂连接场景。 |

`sendTorque_rt(torque, t, ip)` 每次下发一组关节力矩，需要周期性连续调用。循环中任何一次返回负值都应退出，随后关闭力矩接收、停止并抱闸。

```{rubric} 调用案例
```

```cpp
double torque[7] = {0.0};
for (int i = 0; i < 1000; ++i) {
    int ret = sendTorque_rt(torque, 0.05, "192.168.10.75");
    if (ret < 0) break;
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
}
enableTorqueReceiver(false, "192.168.10.75");
stop("192.168.10.75");
holdBrake("192.168.10.75");
```

````
