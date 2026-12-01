"""ROS 2 node for the Carrier drive base.

UNTESTED: written without access to a ROS 2 installation. It only translates between ROS
messages and the `simpo_carrier` package, where the behaviour lives and is tested.

Subscribes:  /cmd_vel (geometry_msgs/Twist)
Publishes:   /odom (nav_msgs/Odometry), the odom -> base_link transform,
             /stop_reason (std_msgs/String, empty while the robot may move)
Services:    /reset_stop (std_srvs/Trigger) clears a latched emergency or bumper stop
Parameters:  simulate (bool, default true) drives simulated motors instead of real ones
"""

import math

import rclpy
from geometry_msgs.msg import TransformStamped, Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from simpo_carrier import Base
from simpo_carrier import Twist as BodyTwist
from simpo_carrier.sim import SimulatedMotors
from std_msgs.msg import String
from std_srvs.srv import Trigger
from tf2_ros import TransformBroadcaster

CYCLE_S = 0.02


class BaseNode(Node):
    def __init__(self):
        super().__init__("carrier_base")
        self.declare_parameter("simulate", True)
        if not self.get_parameter("simulate").value:
            raise NotImplementedError(
                "Real motors are not wired in yet. See simpo_carrier.hoverboard."
            )
        self.motors = SimulatedMotors()
        self.base = Base(self.motors)
        # Hardware inputs; they stay False until the safety microcontroller is connected.
        self.estop = False
        self.bumper = False

        self.create_subscription(Twist, "cmd_vel", self.on_cmd_vel, 10)
        self.odom = self.create_publisher(Odometry, "odom", 10)
        self.stop_reason = self.create_publisher(String, "stop_reason", 10)
        self.transforms = TransformBroadcaster(self)
        self.create_service(Trigger, "reset_stop", self.on_reset)
        self.create_timer(CYCLE_S, self.cycle)

    def now(self) -> float:
        return self.get_clock().now().nanoseconds / 1e9

    def on_cmd_vel(self, message: Twist) -> None:
        self.base.command(BodyTwist(message.linear.x, message.angular.z), self.now())

    def on_reset(self, _request, response):
        response.success = self.base.safety.reset(self.estop, self.bumper)
        response.message = "released" if response.success else "the stop is still pressed"
        return response

    def cycle(self) -> None:
        reason = self.base.step(self.now(), CYCLE_S, estop=self.estop, bumper=self.bumper)
        self.motors.advance(CYCLE_S)
        self.stop_reason.publish(String(data=reason or ""))

        pose = self.base.pose
        stamp = self.get_clock().now().to_msg()
        half = pose.heading / 2

        odom = Odometry()
        odom.header.stamp = stamp
        odom.header.frame_id = "odom"
        odom.child_frame_id = "base_link"
        odom.pose.pose.position.x = pose.x
        odom.pose.pose.position.y = pose.y
        odom.pose.pose.orientation.z = math.sin(half)
        odom.pose.pose.orientation.w = math.cos(half)
        odom.twist.twist.linear.x = self.base.velocity.linear
        odom.twist.twist.angular.z = self.base.velocity.angular
        self.odom.publish(odom)

        transform = TransformStamped()
        transform.header.stamp = stamp
        transform.header.frame_id = "odom"
        transform.child_frame_id = "base_link"
        transform.transform.translation.x = pose.x
        transform.transform.translation.y = pose.y
        transform.transform.rotation.z = math.sin(half)
        transform.transform.rotation.w = math.cos(half)
        self.transforms.sendTransform(transform)


def main():
    rclpy.init()
    node = BaseNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
