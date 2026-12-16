# 巡逻一圈，应该收到什么？

测试环境：Linux Mint 22.3、ROS 2 Jazzy、Python 3.12。

按 [README](../README.md) 启动巡逻。等日志打印 `PATROL_COMPLETE` 后保持节点运行，再用另一个终端订阅任务话题，收到以下三条消息：

| 序号 | 航点 | 栅格坐标 | 任务 |
| ---: | --- | --- | --- |
| 1 | A | (9, 2) | `inspect_door` |
| 2 | B | (2, 5) | `sample_environment` |
| 3 | C | (10, 7) | `check_dock` |

之所以能在巡逻结束后看到这三条消息，是因为发布者在运行期间会保留最近 8 条消息，订阅时也选了 `transient_local` 和 `reliable`。

## 自动测试

- [路径规划](../src/waypoint_patrol/test/test_grid.py)：7 项通过。覆盖三段路线、绕墙、目标不可达、目标落在障碍物上，以及起终点重合。
- [消息收发](../tools/smoke_test.py)：收到 1 张地图、3 段路径和上表中的 3 条任务。顺序正确，每站一次，最后的位置落在 C 点。
- [路线图](../tools/render_route.py)：用同一张地图和规划器重新生成 [SVG](route.svg)，与仓库版本逐字节一致。
