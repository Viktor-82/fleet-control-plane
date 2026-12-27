from models import Robot

robots = [
    Robot(
        robot_id=f"bot-{i:02d}",
        lat=50.2839,
        lon=57.1670
    )
    for i in range(1, 6)
]

for robot in robots:
    print(robot)