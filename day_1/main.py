from collections import defaultdict
from pathlib import Path


def solve(path: Path) -> None:
    text = path.read_text().strip()

    id_counts = defaultdict(int)
    for line in text.splitlines():
        id = int(line)
        id_counts[id] += 1

    id_counts_sorted = sorted(id_counts.items(), key=lambda x: x[1], reverse=True)
    ids_sorted = list(zip(*id_counts_sorted))[0]
    solution = 1
    for i in range(3):
        solution = solution * ids_sorted[i]
    solution_part_1 = solution

    least_common_ids = ids_sorted[-3:]
    solution = 1
    for i in range(3):
        solution = solution * least_common_ids[i]
    solution_part_2 = solution



    print(solution_part_1)
    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
