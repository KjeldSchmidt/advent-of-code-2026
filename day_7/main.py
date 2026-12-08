from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import networkx as nx
from pyvis.network import Network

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

def prune_nodes(graph: nx.Graph):
    def is_dangling_offset_node(node, graph):
        edges = list(graph.in_edges(node, data=True)) + list(graph.out_edges(node, data=True))
        if len(edges) == 1 and "type" in edges[0][2] and edges[0][2]["type"] == "offset":
            return True
        return False

    nodes_to_remove = []
    for node in graph.nodes():
        if is_dangling_offset_node(node, graph):
            nodes_to_remove.append(node)
    graph.remove_nodes_from(nodes_to_remove)


def merge_nodes(graph, node1, node2):
    for u, v, data in list(graph.edges(node2, data=True)):
        if u == node2:
            graph.add_edge(node1, v, **data)
        if v == node2:
            graph.add_edge(u, node1, **data)

    graph.remove_node(node2)

def draw_graph(node_graph):
    # Calculate layout using NetworkX
    pos = nx.spring_layout(node_graph, scale=3)

    # Create interactive visualization
    net = Network(
        height="900px",
        width="100%",
        directed=node_graph.is_directed(),
        bgcolor="#222222",
        font_color="white",
        cdn_resources="in_line"
    )

    # Add nodes with your original color logic
    for node in node_graph.nodes():
        color = (
            "red" if node in ["X", "SHOVEL"]
            else "green" if "mid" in node
            else "yellow" if "," in node
            else "skyblue"
        )

        net.add_node(
            node,
            label="",  # Hide labels by default
            color=color,
            size=10,
            x=float(pos[node][0] * 1000),
            y=float(pos[node][1] * 1000),
            physics=False
        )

    # Add edges and preserve edge labels
    for u, v, data in node_graph.edges(data=True):
        label = data.get("label", "")

        net.add_edge(
            u, v,
            label=str(label),
            font={"size": 10, "color": "purple"},
            smooth={
                "enabled": True,
                "type": "curvedCW",
                "roundness": 0.1
            }
        )

    # Disable physics to preserve NetworkX positions
    net.toggle_physics(False)

    # Generate and open HTML visualization
    html = net.generate_html(notebook=False)
    Path("node_graph.html").write_text(html, encoding="utf-8")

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
            node_graph.add_edge(parts[0], parts[4], label=parts[2], type="offset")

        if "at" in line:
            position = np.array(list(map(int, parts[3].split(","))))
            Node.at(parts[0], position)
            node_graph.add_edge(parts[0], parts[3])

    solution_part_1 = node_registry['SHOVEL'].get_position()

    print(node_graph)
    prune_nodes(node_graph)
    print(node_graph)

    draw_graph(node_graph)
    # solution_part_2 = node_registry['X'].get_position()
    solution_part_2 = 0



    print(solution_part_1)
    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
