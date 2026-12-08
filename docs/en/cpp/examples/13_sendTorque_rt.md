# 13 SendTorque Realtime

This example demonstrates torque streaming: call `enableTorqueReceiver` to turn on the realtime torque receiver, then call `sendTorque_rt` every 50 ms to stream zero torque on all 7 joints for 50 seconds (1,000 commands). Dry-run is the default; the robot is enabled and commands are sent only with `--run`.

```bash
./build/bin/13_sendTorque_rt --model diana7 --ip 192.168.10.75
./build/bin/13_sendTorque_rt --model diana7 --ip 192.168.10.75 --run
```

| API | Purpose |
|---|---|
| `releaseBrake` / `holdBrake` | Release the brake before sending; hold it when finished or on error |
| `enableTorqueReceiver` | Turn the realtime torque receiver on or off |
| `sendTorque_rt` | Periodically send the torques of 7 joints, each command valid for `0.05` s |
| `stop` | Stop when the loop exits or an error occurs |

```{warning}
Zero torque means no extra joint torque is commanded. This example does not hold the position, so the robot may be moved by external force or drift. Before running, make sure no one and no obstacle is near the robot and keep the emergency stop within reach. The example requires a 7-axis robot (such as `diana7`) and exits if the joint count is not 7.
```

```{attention}
Standard Linux does not guarantee hard realtime behavior. This example illustrates the API pattern and is not a production realtime torque controller. Edit the `torque` array in the source to try your own torques.
```

## Example Call Flow

Connect and validate `--model` → joint count must be 7 → print the plan and exit in dry-run → `releaseBrake` and wait 2 seconds → `enableTorqueReceiver(true)` → call `sendTorque_rt` every 50 ms (zero torque, valid for 0.05 s), 1,000 times, leaving the loop on the first failure → `enableTorqueReceiver(false)` → `stop` → `holdBrake` → release the connection.

Whether or not the loop fails, the example turns the torque receiver off, then stops and holds the brake.

### Key Source Snippet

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

// Always leave torque mode and secure the robot, even after a send failure.
enableTorqueReceiver(false, ip);
stop(ip);
holdBrake(ip);
```

## API Usage and Call Examples

### `enableTorqueReceiver`

````{container} api-example-block

| Function | Prototype | Return value |
| --- | --- | --- |
| `enableTorqueReceiver` | `int enableTorqueReceiver(bool bEnable, const char *strIpAddress = "")` | `0` on success, `-1` on failure. |

| Parameter | Direction/type | Meaning |
| --- | --- | --- |
| `bEnable` | Input, `bool` | `true` turns the realtime torque receiver on, `false` turns it off. |
| `strIpAddress` | Input, `const char*`, default `""` | Robot IP; an empty value is suitable only for a single-robot connection. |

The receiver must be turned on before torques are sent, and turned off afterwards (also after a send failure). If turning it on fails, this example stops and holds the brake without entering the send loop.

```{rubric} Call Example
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

| Function | Prototype | Return value |
| --- | --- | --- |
| `sendTorque_rt` | `int sendTorque_rt(double *torque, double t, const char *strIpAddress = "")` | `0` on success; a negative value means failure and carries the error code. |

| Parameter | Direction/type | Meaning |
| --- | --- | --- |
| `torque` | Input, `double[7]` | Torque of each joint; the length is the joint count, 7. All `0.0` in this example. |
| `t` | Input, `double` | Duration of this command in seconds. This example passes `0.05`, matching the 50 ms send period. |
| `strIpAddress` | Input, `const char*`, default `""` | Robot IP; an empty value is suitable only for a single-robot connection. |

`sendTorque_rt(torque, t, ip)` sends one set of joint torques per call and must be called continuously and periodically. Leave the loop on any negative return value, then turn the torque receiver off, stop, and hold the brake.

```{rubric} Call Example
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
