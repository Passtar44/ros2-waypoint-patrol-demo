"""Run with a sourced ROS 2 workspace and an unused ROS_DOMAIN_ID."""
import json
import math
import os
import signal
import subprocess
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid, Path
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import String

from waypoint_patrol.grid import GRID, START, STOPS, plan


def main():
    rclpy.init()
    node = rclpy.create_node("patrol_smoke_test")
    qos = QoSProfile(depth=8, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    received = {kind: [] for kind in ("map", "path", "pose", "task")}
    for kind, msg in (("map", OccupancyGrid), ("path", Path),
                      ("pose", PoseStamped), ("task", String)):
        node.create_subscription(msg, "/waypoint_demo/" + kind, received[kind].append, qos)

    with subprocess.Popen(
        ["ros2", "run", "waypoint_patrol", "patrol", "--ros-args",
         "-p", "seconds_per_cell:=0.1"], start_new_session=True
    ) as process:
        try:
            deadline = time.monotonic() + 25
            while len(received["task"]) < 3 and process.poll() is None:
                if time.monotonic() >= deadline:
                    break
                rclpy.spin_once(node, timeout_sec=0.2)
            # Spin briefly past completion to drain all topics and detect duplicate events.
            until = time.monotonic() + 0.6
            while time.monotonic() < until:
                rclpy.spin_once(node, timeout_sec=0.1)

            tasks = [json.loads(m.data) for m in received["task"]]
            assert tasks == [
                {"seq": seq, "waypoint": name, "task": task, "cell": list(cell),
                 "simulated": True}
                for seq, (name, cell, task) in enumerate(STOPS, 1)
            ], tasks
            assert len(received["map"]) == 1
            grid = received["map"][0]
            assert (grid.info.width, grid.info.height) == (len(GRID[0]), len(GRID))
            assert list(grid.data) == [100 if x == "#" else 0 for row in GRID for x in row]
            assert len(received["path"]) == 3
            start = START
            for path, (_, goal, _) in zip(received["path"], STOPS):
                route = [(math.floor(p.pose.position.x / grid.info.resolution),
                          math.floor(p.pose.position.y / grid.info.resolution)) for p in path.poses]
                assert path.header.frame_id == "map" and route == plan(GRID, start, goal)
                start = goal
            end = received["pose"][-1].pose.position
            assert (math.floor(end.x / grid.info.resolution),
                    math.floor(end.y / grid.info.resolution)) == STOPS[-1][1]
            print("PASS: ROS 2 received 1 grid, 3 valid paths, 3 ordered task events and final pose")
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGINT)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=5)
            node.destroy_node()
            rclpy.try_shutdown()


if __name__ == "__main__":
    main()
