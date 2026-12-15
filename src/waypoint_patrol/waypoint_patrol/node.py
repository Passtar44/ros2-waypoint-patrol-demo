"""Publish a map, simulated pose/route and arrival events. Never command a robot."""
import json
import math

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid, Path
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import String

from .grid import GRID, START, STOPS, plan


class Patrol(Node):
    resolution = 0.4

    def __init__(self):
        super().__init__("patrol", namespace="waypoint_demo")
        period = self.declare_parameter("seconds_per_cell", 0.2).value
        if not math.isfinite(period) or period <= 0:
            raise ValueError("seconds_per_cell must be finite and positive")
        retained = QoSProfile(depth=8, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.map_pub = self.create_publisher(OccupancyGrid, "map", retained)
        self.path_pub = self.create_publisher(Path, "path", retained)
        self.pose_pub = self.create_publisher(PoseStamped, "pose", retained)
        self.task_pub = self.create_publisher(String, "task", retained)
        self.position = START
        self.steps = iter(())
        self.pending = None
        self.stops = iter(STOPS)
        self.seq = 0
        self.publish_map()
        self.pose_pub.publish(self.pose(self.position))
        self.timer = self.create_timer(period, self.tick)

    def pose(self, point):
        msg = PoseStamped()
        msg.header.frame_id = "map"
        msg.header.stamp = self.get_clock().now().to_msg()
        x, y = point
        msg.pose.position.x = (x + 0.5) * self.resolution
        msg.pose.position.y = (y + 0.5) * self.resolution
        msg.pose.orientation.w = 1.0
        return msg

    def publish_map(self):
        msg = OccupancyGrid()
        msg.header.frame_id = "map"
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.info.map_load_time = msg.header.stamp
        msg.info.height, msg.info.width = len(GRID), len(GRID[0])
        msg.info.resolution = self.resolution
        msg.info.origin.orientation.w = 1.0
        msg.data = [100 if cell == "#" else 0 for row in GRID for cell in row]
        self.map_pub.publish(msg)

    def tick(self):
        point = next(self.steps, None)
        if point is not None:
            self.position = point
            self.pose_pub.publish(self.pose(point))
            return
        if self.pending is not None:
            name, _, task = self.pending
            self.seq += 1
            event = {"seq": self.seq, "waypoint": name, "task": task,
                     "cell": list(self.position), "simulated": True}
            self.task_pub.publish(String(data=json.dumps(event)))
            self.get_logger().info(f"ARRIVED {name}: {task}")
            self.pending = None
        stop = next(self.stops, None)
        if stop is None:
            self.get_logger().info("PATROL_COMPLETE: 3 simulated arrival events")
            self.timer.cancel()
            return
        route = plan(GRID, self.position, stop[1])
        self.pending = stop
        self.steps = iter(route[1:])
        msg = Path()
        msg.poses = [self.pose(point) for point in route]
        msg.header = msg.poses[0].header
        self.path_pub.publish(msg)


def main():
    rclpy.init()
    node = None
    try:
        node = Patrol()
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()
