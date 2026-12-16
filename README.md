# ROS 2 航点巡逻 · Waypoint Patrol

模拟机器人从 S 出发，绕过墙，依次去 A、B、C。到 A 发出「检查门」的消息，到 B 发「环境采样」，到 C 发「检查停靠点」。试着订阅任务话题，就能看到每条消息是在走到哪一格时发出来的。

![巡逻路线：从 S 出发，按蓝、橙、紫三段路径经过 A、B、C](docs/route.svg)

灵感来自一场用 ROS 1 Noetic 的机器人比赛。我把到点触发任务这部分单独拿出来，用 ROS 2 Jazzy 和一张 12 × 9 的栅格图做了这个演示。

## 跑一圈

装好 ROS 2 Jazzy、colcon 和 [package.xml](src/waypoint_patrol/package.xml) 列出的依赖。在仓库根目录打开终端：

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select waypoint_patrol
source install/local_setup.bash
export ROS_DOMAIN_ID=89 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
ros2 run waypoint_patrol patrol
```

每 0.2 秒走一格。看见这四行，先让节点继续运行：

```text
ARRIVED A: inspect_door
ARRIVED B: sample_environment
ARRIVED C: check_dock
PATROL_COMPLETE: 3 simulated arrival events
```

另开一个终端，读出刚才的三条消息：

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=89 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
ros2 topic echo /waypoint_demo/task std_msgs/msg/String \
  --qos-durability transient_local --qos-reliability reliable --qos-depth 8 --full-length
```

第二条消息的内容是：

```json
{"seq": 2, "waypoint": "B", "task": "sample_environment", "cell": [2, 5], "simulated": true}
```

`[2, 5]` 是栅格坐标。想接自己的采样程序，可以订阅这个话题，收到 `sample_environment` 再开始采样。看完后在两个终端分别按 Ctrl+C。

## 路线和消息

[grid.py](src/waypoint_patrol/waypoint_patrol/grid.py) 里有地图、起点和三个航点。每段路用广度优先搜索找最短路径，只能上下左右走。[node.py](src/waypoint_patrol/waypoint_patrol/node.py) 按顺序发布位置，到站后发一次任务消息。

| 话题 | 消息类型 | 内容 |
| --- | --- | --- |
| `/waypoint_demo/map` | OccupancyGrid | 每格边长 0.4 m 的地图 |
| `/waypoint_demo/path` | Path | 当前路段的全部路径点 |
| `/waypoint_demo/pose` | PoseStamped | 当前格子的中心位置 |
| `/waypoint_demo/task` | String | 到站事件，内容为 JSON |

用 RViz 看路线时，把 Fixed Frame 设为 `map`，分别添加 Map、Path 和 Pose。Map 和 Path 的 Durability 选 Transient Local，便于接收节点先前发布的数据。

## 测试

回到第一个终端。冒烟测试会自己启动节点，先停掉手动运行的那一个。

```bash
colcon test --packages-select waypoint_patrol
colcon test-result --verbose
python3 tools/smoke_test.py
python3 tools/render_route.py  # 重新生成上面的路线图
```

[查看测试结果和三站消息](docs/verification.md)
