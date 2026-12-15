import pytest
from waypoint_patrol.grid import GRID, START, STOPS, plan


@pytest.mark.parametrize("start,goal", zip(
    [START] + [s[1] for s in STOPS[:-1]], [s[1] for s in STOPS],
))
def test_each_patrol_leg_uses_adjacent_free_cells(start, goal):
    path = plan(GRID, start, goal)
    assert path[0] == start and path[-1] == goal
    assert all(GRID[y][x] == "." for x, y in path)
    assert all(abs(x - xx) + abs(y - yy) == 1
               for (x, y), (xx, yy) in zip(path, path[1:]))


def test_shortest_path_detours_around_wall():
    path = plan(("...", ".#.", "..."), (0, 1), (2, 1))
    assert len(path) == 5


def test_unreachable_fails_instead_of_arriving():
    with pytest.raises(ValueError, match="unreachable"):
        plan((".#.",), (0, 0), (2, 0))


def test_blocked_goal_rejected():
    with pytest.raises(ValueError, match="free cells"):
        plan((".#",), (0, 0), (1, 0))


def test_same_cell():
    assert plan((".",), (0, 0), (0, 0)) == [(0, 0)]
