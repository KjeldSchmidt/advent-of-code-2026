from pathlib import Path

def get_instructions(line: str) -> str:
    instructions = ""
    for instruction_length in range(1, len(line) + 1):
        candidate_instructions = ""
        for instruction_position in range(instruction_length):
            current_letter_assignment = "?"
            for letter_position in range(instruction_position, len(line), instruction_length):
                if current_letter_assignment == line[letter_position]:
                    continue

                if line[letter_position] == "?":
                    continue

                if current_letter_assignment == "?":
                    current_letter_assignment = line[letter_position]
                    continue

                current_letter_assignment = "#"


            candidate_instructions += current_letter_assignment

        if "#" not in candidate_instructions:
            instructions = candidate_instructions
            break

    return instructions

def solve(path: Path) -> None:
    text = path.read_text().strip()
    solution_part_1 = 0
    for line in text.splitlines():
        instruction_count = len(get_instructions(line))
        solution_part_1 += instruction_count

    long_code = text.replace("\n", "")
    solution_part_2 = len(get_instructions(long_code))

    print(solution_part_1)
    print(solution_part_2)


if __name__ == "__main__":
    solve(Path("input.txt"))
