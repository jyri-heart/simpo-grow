"""Start the Carrier base with simulated motors: `ros2 launch simpo_carrier_ros sim.launch.py`."""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription(
        [
            Node(
                package="simpo_carrier_ros",
                executable="base",
                parameters=[{"simulate": True}],
                output="screen",
            )
        ]
    )
