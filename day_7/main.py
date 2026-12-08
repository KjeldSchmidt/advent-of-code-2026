from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import networkx as nx
from networkx import Graph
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

def flood_equal_nodes_with_position_if_exists(graph, node)-> int:
    flooded_neighbours = 0
    for self, neighbour, data in graph.edges(node, data=True):
        if "label" in data and data["label"] == "is":
            neighbour_data = graph.nodes[neighbour]
            if "pos" in neighbour_data:
                nx.set_node_attributes(graph, {node: neighbour_data["pos"]}, name="pos")
                flooded_neighbours += 1

    return flooded_neighbours

def flood_offset_nodes(graph, node)-> int:
    flooded_neighbours = 0
    for self, neighbour, data in graph.edges(node, data=True):
        if "offset" in data:
            neighbour_data = graph.nodes[neighbour]
            offset = data["offset"]
            if "pos" in neighbour_data:
                nx.set_node_attributes(graph, {node: neighbour_data["pos"]+offset}, name="pos")
                flooded_neighbours += 1

    return flooded_neighbours

def flood_node_positions(graph: nx.Graph):

    stable_graph = False
    while not stable_graph:
        flooded_equality_positions = 0
        flooded_offset_nodes = 0
        for node, data in graph.nodes(data=True):
            if "pos" in data:
                continue

            flooded_equality_positions += flood_equal_nodes_with_position_if_exists(graph, node)
            flooded_offset_nodes += flood_offset_nodes(graph, node)

        print(f"{flooded_equality_positions=}")
        print(f"{flooded_offset_nodes=}")
        if flooded_equality_positions + flooded_offset_nodes == 0:
            stable_graph = True



def enhance_graph_nodes(graph: nx.Graph):
    midpoint_diamond_quality(graph)

def midpoint_diamond_quality(graph: Graph):
    def get_midpoint_equivalences_matcher():
        pattern_graph = nx.DiGraph()
        pattern_graph.add_edge("A", "A mid B")
        pattern_graph.add_edge("B", "A mid B")
        pattern_graph.add_edge("B", "B mid C")
        pattern_graph.add_edge("C", "B mid C")
        pattern_graph.add_edge("A mid B", "D", label="mid")
        pattern_graph.add_edge("B mid C", "D", label="mid")
        matcher = nx.algorithms.isomorphism.DiGraphMatcher(graph, pattern_graph)
        return matcher

    matcher = get_midpoint_equivalences_matcher()
    for isomorphism in matcher.subgraph_isomorphisms_iter():
        structure_to_real_node = {v: k for k, v in isomorphism.items()}
        nx.set_node_attributes(
            node_graph,
            {
                structure_to_real_node["B"]: True,
                structure_to_real_node["D"]: True,
                structure_to_real_node["A mid B"]: True,
                structure_to_real_node["B mid C"]: True,
            },
            name="redundant"
        )

    for monomorphism in matcher.subgraph_monomorphisms_iter():
        structure_to_real_node = {v: k for k, v in monomorphism.items()}
        a = structure_to_real_node["A"]
        c = structure_to_real_node["C"]
        graph.add_edge(a, c, label="is")
        graph.add_edge(c, a, label="is")


def merge_nodes(graph, node1, node2):
    for u, v, data in list(graph.edges(node2, data=True)):
        if u == node2:
            graph.add_edge(node1, v, **data)
        if v == node2:
            graph.add_edge(u, node1, **data)

    graph.remove_node(node2)

def draw_graph(node_graph):
    # Calculate layout using NetworkX
    g_pos = nx.spring_layout(node_graph, scale=3)

    # Create interactive visualization
    net = Network(
        height="900px",
        width="100%",
        directed=node_graph.is_directed(),
        bgcolor="#222222",
        font_color="white",
        cdn_resources="in_line"
    )

    for node, data in node_graph.nodes(data=True):
        has_position = 'pos' in data
        n_pos = data['pos'] if has_position else None
        color = (
            "red" if node in ["X", "SHOVEL"]
            else "grey" if 'redundant' in data and data['redundant']
            else "green" if "mid" in node
            else "yellow" if has_position
            else "skyblue"
        )

        net.add_node(
            node,
            label=f"{node}\n{n_pos}" if has_position else node,
            color=color,
            size=10,
            x=float(g_pos[node][0] * 1000),
            y=float(g_pos[node][1] * 1000),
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

            merge_label = f"{parts[3]}\nmid\n{parts[5]}" if parts[3] < parts[5] else f"{parts[5]}\nmid\n{parts[3]}"
            node_graph.add_edge(parts[3], merge_label)
            node_graph.add_edge(parts[5], merge_label)

            node_graph.add_edge(merge_label, parts[0], label="is", type="is")
            node_graph.add_edge(parts[0], merge_label, label="is", type="is")

        if "from" in line:
            offset = np.array(list(map(int, parts[2].split(","))))
            Node.offset(parts[0], parts[4], offset)
            node_graph.add_edge(parts[0], parts[4], label=parts[2], type="offset", offset=offset)
            node_graph.add_edge(parts[4], parts[0], label=parts[2], type="offset", offset=-offset)

        if "at" in line:
            position = np.array(list(map(int, parts[3].split(","))))
            Node.at(parts[0], position)
            node_graph.add_node(parts[0], pos=position)

    solution_part_1 = node_registry['SHOVEL'].get_position()

    print(node_graph)
    enhance_graph_nodes(node_graph)
    print(node_graph)
    flood_node_positions(node_graph)

    draw_graph(node_graph)
    # solution_part_2 = node_registry['X'].get_position()
    solution_part_2 = 0



    print(solution_part_1)
    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
