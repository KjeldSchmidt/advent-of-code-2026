from pathlib import Path
from collections import Counter

waypoints = "roygbv"

def solve(path: Path) -> None:
    text = path.read_text().strip()
    distance_travelled = get_distance_from_path(text)
    solution_part_1 = distance_travelled

    maximum_distance_order = "rvbgyo"
    target_counts = Counter(text)
    new_directions = ""
    for node_type in maximum_distance_order:
        new_directions += node_type * target_counts[node_type]
    solution_part_2 = get_distance_from_path(new_directions)



    print(solution_part_1)
    print(solution_part_2)


def get_distance_from_path(text: str) -> int:
    distance_travelled = 0
    current_waypoint = "r"
    for next_waypoint in text:
        distance = (waypoints.index(next_waypoint) - waypoints.index(current_waypoint)) % 6
        distance = 6 if distance == 0 else distance
        distance_travelled += distance
        current_waypoint = next_waypoint
    return distance_travelled


if __name__ == "__main__":
    solve(Path("input.txt"))
