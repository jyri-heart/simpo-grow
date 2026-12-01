# Robotics

Software for the robots. The rough design of the robot family is in
[docs/robots.md](../docs/robots.md).

| Directory | Contents | Status |
|---|---|---|
| [`carrier/`](carrier/) | Drive logic and simulator for the Carrier base (`simpo_carrier`): kinematics, limits, safety, navigation to a point. Plain Python | Tested in simulation |
| [`ros2/simpo_carrier_ros/`](ros2/simpo_carrier_ros/) | ROS 2 node that connects the drive logic to `/cmd_vel` and `/odom` | Written, never run |

```sh
uv run simpo-carrier-sim           # drive a simulated Carrier around a room
uv run pytest robotics/carrier
```

The hardware design of the Carrier is in
[`hardware/robots/carrier/`](../hardware/robots/carrier/README.md).
