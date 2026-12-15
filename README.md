# Waypoint Patrol Demo | ROS 2 航点巡逻演示

A robot-free ROS 2 Jazzy demo that plans around obstacles on a synthetic occupancy grid and emits a task only after reaching each waypoint.

将巡逻拆成三个动作：在二维栅格上规划路径、按格更新模拟位置、到点后发出该站的任务事件。三个站点分别触发门点巡检、环境采样和停车点检查。**只有事件，没有实际采样、图像识别或电机控制。**

![Demo route on a synthetic occupancy grid](docs/route.svg)

## Run / 运行

需要 ROS 2 Jazzy、colcon 和 package.xml 中声明的 ROS 包。下列命令在项目根目录运行：

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select waypoint_patrol
source install/local_setup.bash
export ROS_DOMAIN_ID=89 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
ros2 run waypoint_patrol patrol
```

日志会依次打印 `ARRIVED A/B/C`，最后打印 `PATROL_COMPLETE`。节点会继续保留 ROS 发布者供查看，按 Ctrl+C 退出。另开终端、加载同样的环境并使用同样的 domain 后，可运行：

```bash
ros2 topic echo /waypoint_demo/task --qos-durability transient_local
```

| Topic | Data |
|---|---|
| `/waypoint_demo/map` | OccupancyGrid，合成障碍地图 |
| `/waypoint_demo/path` | Path，每段四邻接最短路径 |
| `/waypoint_demo/pose` | PoseStamped，模拟位置 |
| `/waypoint_demo/task` | String（JSON），只在到点后发布的任务事件 |

四个主题使用 `map` 坐标系（任务事件附栅格坐标）。若已有 RViz，可把 Fixed Frame 设为 `map`，添加对应 Map、Path 和 Pose；Map/Path 选择 Transient Local 可接收已发出的数据。本演示不需要 TF、Nav2、真实传感器或底盘。RViz 显示未列入本次实测。

## Verify / 复核

```bash
colcon test --packages-select waypoint_patrol
colcon test-result --verbose
python3 tools/smoke_test.py
python3 tools/render_route.py   # 可选，重新生成路线 SVG
```

冒烟测试会自行启动 demo，请先停止手动启动的同名节点。它从 ROS 2 主题收消息，验证地图数据、三段路径、三个按序且不重复的到点事件以及终点位置。路线图由同一张合成地图和同一个规划器生成。

## Provenance / 与比赛项目的关系

- 灵感来自一次使用 ROS 1 Noetic 的机器人比赛。这里演示的是独立实现，不是比赛队伍的仓库。
- 本仓是另写的 ROS 2 教学/作品演示，复现「航点 → 到达 → 触发任务」这一思路，不是原赛队代码迁移或实车性能证明。不含原工程源码、赛场地图、照片、日志或任何比赛原始素材。
- 若未来用真实导航替换模拟器，优先把路径执行交给 [Nav2 Waypoint Follower](https://docs.nav2.org/jazzy/configuration_and_development/configuration_guide/core_servers/waypoint_follower/)，保留自己的到点任务和自动化测试。
- 这是公开作品演示，暂未附开源许可证。实测范围见 [验证记录](docs/verification.md)。
