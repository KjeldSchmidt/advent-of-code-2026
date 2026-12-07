from collections import defaultdict
from pathlib import Path
import networkx as nx
import numpy as np
import matplotlib.pyplot as plt


def solve(path: Path) -> None:
    text = path.read_text().strip()
    solution_part_1 = 0
    solution_part_2 = 0

    lights_graph = nx.Graph()
    for line in text.splitlines():
        lamp, connections = line.split("-")
        connections = connections.split(",")
        for neighbor in connections:
            lights_graph.add_edge(int(lamp), int(neighbor))

    degree_counts = defaultdict(int)
    for node, degree in lights_graph.degree:
        degree_counts[degree] += 1

    side_length = int(len(lights_graph.nodes) ** 0.5)
    square_graph = nx.grid_2d_graph(side_length, side_length)

    nx.draw(lights_graph, with_labels=True)
    plt.show()

    mapping = nx.isomorphism.GraphMatcher(lights_graph, square_graph).match().__next__()
    pos_to_light_id = {pos: light_id for light_id, pos in mapping.items()}
    solution_part_1 = pos_to_light_id[(20, 20)]

    print(solution_part_1)


    for mapping in nx.isomorphism.GraphMatcher(lights_graph, square_graph).match():
        target_location_1 = np.array([47,30])
        target_location_2 = np.array([29,59])
        target_location_3 = np.array([56,35])
        vector_1_2 = target_location_2 - target_location_1
        actual_location_1 = np.array(mapping[1])
        actual_location_2 = np.array(mapping[2])
        actual_location_3 = np.array(mapping[3])
        if np.array_equal(vector_1_2, actual_location_2 - actual_location_1):
            offset = target_location_1 - actual_location_1
            solution_part_2 = np.array(mapping[2026]) + offset
            break


    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
