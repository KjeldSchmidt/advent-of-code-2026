from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import networkx as nx
import matplotlib.pyplot as plt

node_registry: dict[str, "Node"] = {}
node_graph: nx.Graph = nx.DiGraph()

class Relation(ABC):
    @abstractmethod
    def resolve(self)-> np.ndarray: ...

@dataclass
class At(Relation):
    coordinates: np.ndarray

    def resolve(self) -> np.ndarray:
        return self.coordinates

@dataclass
class Offset(Relation):
    anchor: str
    offset: np.ndarray

    def resolve(self) -> np.ndarray:
        return node_registry[self.anchor].get_position() + self.offset

@dataclass
class Between(Relation):
    anchor_1: str
    anchor_2: str

    def resolve(self) -> np.ndarray:
        a1_pos = node_registry[self.anchor_1].get_position()
        a2_pos = node_registry[self.anchor_2].get_position()
        return a1_pos + ((a2_pos - a1_pos) // 2)


class Node:
    label: str
    relation: Relation
    position: np.ndarray | None

    def __init__(self, label: str, relation) -> None:
        self.label = label
        self.relation = relation
        self.position = None
        node_registry[label] = self

    def get_position(self)-> np.ndarray:
        if self.position is None:
            self.position = self.relation.resolve()

        return self.position

    @staticmethod
    def at(label: str, coordinates: np.ndarray) -> "Node":
        return Node(label, relation=At(coordinates))

    @staticmethod
    def offset(label: str, anchor, offset: np.ndarray) -> "Node":
        return Node(label, relation=Offset(anchor, offset))

    @staticmethod
    def between(label, anchor1, anchor2) -> "Node":
        return Node(label, relation=Between(anchor1, anchor2))

def get_node_position(node_label: str, node_graph: nx.Graph, known_positions: dict[str, np.ndarray], unknown_positions: list[str]) -> np.ndarray:
    return node_graph.nodes[node_label]["pos"]

def prune_uncomputable_nodes(graph: nx.Graph):
    for node in

def merge_nodes(graph, node1, node2):
    for u, v, data in list(graph.edges(node2, data=True)):
        if u == node2:
            graph.add_edge(node1, v, **data)
        if v == node2:
            graph.add_edge(u, node1, **data)

    graph.remove_node(node2)

def solve(path: Path) -> None:
    text = path.read_text().strip()

    for line in text.splitlines():
        parts = line.split()
        if "between" in line:
            Node.between(parts[0], parts[3], parts[5])

            merge_label = f"{parts[3]} mid {parts[5]}" if parts[3] < parts[5] else f"{parts[5]}\nmid\n{parts[3]}"
            node_graph.add_edge(parts[3], merge_label)
            node_graph.add_edge(parts[5], merge_label)

            node_graph.add_edge(merge_label, parts[0], label="mid")

        if "from" in line:
            offset = np.array(list(map(int, parts[2].split(","))))
            Node.offset(parts[0], parts[4], offset)
            node_graph.add_edge(parts[0], parts[4], label=parts[2])

        if "at" in line:
            position = np.array(list(map(int, parts[3].split(","))))
            Node.at(parts[0], position)
            node_graph.add_node(parts[0], coordinates=position)

    solution_part_1 = node_registry['SHOVEL'].get_position()

    print(node_graph)
    prune_uncomputable_nodes(node_graph)
    colors = ["red" if node == "X" else "green" if "mid" in node else "skyblue" for node in node_graph.nodes()]
    pos = nx.spring_layout(node_graph)
    edge_labels = nx.get_edge_attributes(node_graph, "label")
    nx.draw(node_graph, pos=pos, with_labels=True, font_size=6, node_size=100, node_color=colors, connectionstyle="arc3,rad=0.1", font_color="purple")
    nx.draw_networkx_edge_labels(node_graph, pos, edge_labels=edge_labels, font_size=6)
    plt.show()
    # solution_part_2 = node_registry['X'].get_position()
    solution_part_2 = 0



    print(solution_part_1)
    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
