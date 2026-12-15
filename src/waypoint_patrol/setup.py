from setuptools import setup

setup(
    name="waypoint_patrol", version="0.1.0",
    packages=["waypoint_patrol"],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/waypoint_patrol"]),
        ("share/waypoint_patrol", ["package.xml"]),
    ],
    maintainer="Passtar44", maintainer_email="62736725+Passtar44@users.noreply.github.com",
    description="ROS 2 waypoint patrol on a synthetic occupancy grid",
    tests_require=["pytest"],
    license="Unlicensed",
    entry_points={"console_scripts": ["patrol = waypoint_patrol.node:main"]},
)
