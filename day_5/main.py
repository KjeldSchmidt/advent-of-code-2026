from itertools import product, repeat
from pathlib import Path
from typing import Callable


def parse_instruction(instruction_raw: str)-> Callable[[int], int] | None:
    instruction_raw = instruction_raw.strip("[]")
    handler: Callable[[int], int] | None = None
    if instruction_raw.startswith("*"):
        a = int(instruction_raw[1:])
        handler = lambda x: x*a

    if instruction_raw.startswith("/"):
        a = int(instruction_raw[1:])
        handler = lambda x: x//a

    if "->" in instruction_raw:
        old: str = instruction_raw[0]
        new = instruction_raw[3]
        handler = lambda x: int(str(x).replace(old, new))

    if instruction_raw == "bksp":
        handler = lambda x: x//10

    if instruction_raw == "oct":
        handler = lambda x: int(format(x, "o"))

    if instruction_raw.isnumeric():
        a = int(instruction_raw[0])
        handler = lambda x: x * 10 + a

    return handler

def solve(path: Path) -> None:
    text = path.read_text().strip()
    solution_part_1 = 0
    solution_part_2 = 0

    available_instructions = []
    for instruction_raw in text.split():
        instruction = parse_instruction(instruction_raw)
        if instruction is None:
            print(f"Error, couldn't parse {instruction_raw}")
            continue

        available_instructions.append(instruction)

    possible_numbers = set()
    instruction_sequences = [s for r in range(4) for s in product(available_instructions, repeat=r)]
    for instructions in instruction_sequences:
        display = 0
        for instruction in instructions:
            display = instruction(display)

        possible_numbers.add(display)

    solution_part_1 = sum(possible_numbers)


    reached_values = {0}
    processing_queue = [0]

    while len(processing_queue) != 0:
        display = processing_queue.pop()
        for instruction in available_instructions:
            next_num = instruction(display)
            if next_num > 9999:
                continue

            if next_num not in reached_values:
                processing_queue.append(next_num)
                reached_values.add(next_num)

        # print(f"Reached {len(reached_values)} different values, with {len(processing_queue)} more to process")

    solution_part_2 = sum(reached_values)

    print(solution_part_1)
    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
