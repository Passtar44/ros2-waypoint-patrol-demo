"""Deterministic, four-connected planning in a hand-built synthetic map."""
from collections import deque

GRID = (
    "############",
    "#..........#",
    "#...#......#",
    "#...#..##..#",
    "#...#..##..#",
    "#..........#",
    "#..###.....#",
    "#..........#",
    "############",
)
START = (1, 1)
STOPS = (
    ("A", (9, 2), "inspect_door"),
    ("B", (2, 5), "sample_environment"),
    ("C", (10, 7), "check_dock"),
)


def plan(grid, start, goal):
    width, height = len(grid[0]), len(grid)

    def allowed(p):
        x, y = p
        return 0 <= x < width and 0 <= y < height and grid[y][x] == "."

    if not allowed(start) or not allowed(goal):
        raise ValueError("start and goal must be inside free cells")
    queue, parent = deque([start]), {start: None}
    while queue:
        point = queue.popleft()
        if point == goal:
            path = []
            while point is not None:
                path.append(point)
                point = parent[point]
            return path[::-1]
        x, y = point
        for other in [(x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)]:
            if allowed(other) and other not in parent:
                parent[other] = point
                queue.append(other)
    raise ValueError("goal is unreachable")
