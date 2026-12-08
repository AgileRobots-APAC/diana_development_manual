# 13 SendTorque Realtime

This example demonstrates torque streaming: call `enableTorqueReceiver` to turn on the realtime torque receiver, then call `sendTorque_rt` every 50 ms to stream zero torque on all 7 joints for 50 seconds (1,000 commands). Dry-run is the default; the robot is enabled and commands are sent only with `--run`.

```bash
python3 examples/13_sendTorque_rt/main.py --model diana7 --ip 192.168.10.75
python3 examples/13_sendTorque_rt/main.py --model diana7 --ip 192.168.10.75 --run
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
Standard Linux does not guarantee hard realtime behavior. This example illustrates the API pattern and is not a production realtime torque controller. Edit the `torque` list in the source to try your own torques.
```

## Example Call Flow

Validate `--model` → joint count must be 7 → print the plan and exit in dry-run → `releaseBrake` and wait 2 seconds → `enableTorqueReceiver(True)` → call `sendTorque_rt` every 50 ms (zero torque, valid for 0.05 s), 1,000 times, leaving the loop on the first failure → `enableTorqueReceiver(False)` → `stop` → `holdBrake` → release resources.

Whether or not the loop fails, the example turns the torque receiver off, then stops and holds the brake.

### Key Source Snippet

```python
TORQUE_DOF = 7
TORQUE_HOLD_SECONDS = 0.05

api.enableTorqueReceiver(True, args.ip)

torque = [0.0] * TORQUE_DOF
send_ok = True
for _ in range(SEND_CYCLE_COUNT):
    send_ok = api.sendTorque_rt(torque, TORQUE_HOLD_SECONDS, args.ip)
    if not send_ok:
        break
    time.sleep(SEND_PERIOD_SECONDS)

# Always leave torque mode and secure the robot, even after a send failure.
api.enableTorqueReceiver(False, args.ip)
api.stop(args.ip)
api.holdBrake(args.ip)
```

## API Usage and Call Examples

### `enableTorqueReceiver`

````{container} api-example-block

| Function | Prototype | Return value |
|---|---|---|
| `enableTorqueReceiver` | `enableTorqueReceiver(bEnable, ipAddress='')` | True on success, False on failure |

| Parameter | Direction/type | Meaning |
| --- | --- | --- |
| `bEnable` | Input, `bool` | `True` turns the realtime torque receiver on, `False` turns it off. |
| `ipAddress` | Input, `str`, default `''` | Robot IP; an empty value is suitable only for a single-robot connection. |

The receiver must be turned on before torques are sent, and turned off afterwards (also after a send failure). If turning it on fails, this example stops and holds the brake without entering the send loop.

```python
if not api.enableTorqueReceiver(True, ip):
    print("enableTorqueReceiver(True) failed")
```

````

### `sendTorque_rt`

````{container} api-example-block

| Function | Prototype | Return value |
|---|---|---|
| `sendTorque_rt` | `sendTorque_rt(torque, t, ipAddress='')` | True on success, False on failure |

| Parameter | Direction/type | Meaning |
| --- | --- | --- |
| `torque` | Input, `list[float]` (length 7) | Torque of each joint. The wrapper's internal buffer holds exactly 7 elements, so passing more than 7 overruns it; all `0.0` in this example. |
| `t` | Input, `float` | Duration of this command in seconds. This example passes `0.05`, matching the 50 ms send period. |
| `ipAddress` | Input, `str`, default `''` | Robot IP; an empty value is suitable only for a single-robot connection. |

`sendTorque_rt(torque, t, ip)` sends one set of joint torques per call and must be called continuously and periodically. Leave the loop on any False return value, then turn the torque receiver off, stop, and hold the brake.

```python
torque = [0.0] * 7
for _ in range(1000):
    if not api.sendTorque_rt(torque, 0.05, ip):
        break
    time.sleep(0.05)
api.enableTorqueReceiver(False, ip)
api.stop(ip)
api.holdBrake(ip)
```

````
