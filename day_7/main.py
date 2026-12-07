from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

import numpy as np

node_registry: dict[str, "Node"] = {}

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

def solve(path: Path) -> None:
    text = path.read_text().strip()

    for line in text.splitlines():
        parts = line.split()
        if "between" in line:
            Node.between(parts[0], parts[3], parts[5])

        if "from" in line:
            offset = np.array(list(map(int, parts[2].split(","))))
            Node.offset(parts[0], parts[4], offset)

        if "at" in line:
            position = np.array(list(map(int, parts[3].split(","))))
            Node.at(parts[0], position)

    solution_part_1 = node_registry['SHOVEL'].get_position()
    # solution_part_2 = node_registry['X'].get_position()
    solution_part_2 = 0



    print(solution_part_1)
    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
