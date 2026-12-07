import random
from pathlib import Path
import numpy as np

def gen_points(x0, y0, x1, y1):
    for x in range(x0, x1):
        for y in range(y0, y1):
            yield x, y


def solve(path: Path) -> None:
    text = path.read_text().strip().splitlines()
    forest = np.array([[1 if char == '#' else 0 for char in line] for line in text])
    height, width = forest.shape

    square_count = 0
    rotated_square_count = 0
    for upper_left in gen_points(0, 0, width-1, height-1):
        maximum_sidelength = min(width - upper_left[0], height - upper_left[1])
        for sidelength in range(1, maximum_sidelength):
            lower_right = (upper_left[0] + sidelength, upper_left[1] + sidelength)
            x0, y0, x1, y1 = upper_left[0], upper_left[1], lower_right[0], lower_right[1]
            tree_count = forest[x0, y0] + forest[x1, y0] + forest[x0, y1] + forest[x1, y1]
            if tree_count == 4:
                square_count += 1
                rotated_square_count += 1

            for rotation in range(1, sidelength):
                rotated_tree_count = forest[x0+rotation, y0] + forest[x1, y0+rotation] + forest[x0, y1-rotation] + forest[x1 - rotation, y1]
                if rotated_tree_count == 4:
                    rotated_square_count += 1

    solution_part_1 = square_count
    solution_part_2 = rotated_square_count



    print(solution_part_1)
    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
