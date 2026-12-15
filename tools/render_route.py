"""Render the demo's actual deterministic grid and routes as a standalone SVG."""
from pathlib import Path
from waypoint_patrol.grid import GRID, START, STOPS, plan

scale = 35
height = len(GRID)

def center(cell):
    x, y = cell
    return (30 + x * scale + scale / 2, 70 + (height - 1 - y) * scale + scale / 2)

parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="570" height="476" viewBox="0 0 570 476">',
    '<rect width="570" height="476" rx="16" fill="#101b2d"/>',
    '<g font-family="system-ui,sans-serif">',
    '<text x="30" y="34" fill="#f1f5f9" font-size="23" font-weight="bold">Waypoint Patrol · ROS 2</text>',
    '<text x="30" y="55" fill="#a4b5cc" font-size="13">Synthetic occupancy grid · three task triggers · no robot required</text>',
]
for y, row in enumerate(GRID):
    for x, cell in enumerate(row):
        cx, cy = center((x, y))
        color = "#314760" if cell == "#" else "#e6eef6"
        parts.append(f'<rect x="{cx-scale/2}" y="{cy-scale/2}" width="34" height="34" fill="{color}"/>')

start = START
colors = ("#087e91", "#c45b14", "#7048c5")
for i, ((name, goal, task), color) in enumerate(zip(STOPS, colors)):
    offset = (i - 1) * 4
    points = " ".join(f"{x+offset},{y+offset}" for x, y in map(center, plan(GRID, start, goal)))
    parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>')
    label = task.replace("_", " ")
    parts.append(f'<text x="30" y="{409+22*i}" fill="#e6eef6" font-size="14">0{i+1}  {name}  ·  {label}</text>')
    start = goal
for name, point in [("S", START)] + [(name, cell) for name, cell, _ in STOPS]:
    x, y = center(point)
    parts.append(f'<circle cx="{x}" cy="{y}" r="12" fill="#102137" stroke="#fff" stroke-width="1.5"/>')
    parts.append(f'<text x="{x}" y="{y+4}" fill="#fff" text-anchor="middle" font-size="12">{name}</text>')
parts.append('</g></svg>')
(Path(__file__).resolve().parents[1] / "docs" / "route.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")
