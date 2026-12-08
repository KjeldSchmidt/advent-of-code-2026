from functools import lru_cache
from pathlib import Path

iterations_to_ranges = {}

def password_generation_step(phrase: str, n: int)-> str:
    copy_section = phrase[n-1:(2*n)-1]
    inverted = copy_section[-1::-1]
    return phrase + inverted

def solve(path: Path) -> None:
    text = path.read_text().strip().splitlines()
    seed = text[0].split()[1]
    password_start = int(text[1].split()[2])
    password_length = int(text[2].split()[2])
    solution_part_1 = stupid_password_derivation(password_length, password_start, seed)
    print(solution_part_1)

    solution_part_1 = smart_password_derivation(password_length, password_start, seed)

    password_start = password_start + 100000000000000
    solution_part_2 = smart_password_derivation(password_length, password_start, seed)

    print(solution_part_1)
    print(solution_part_2)


def stupid_password_derivation(password_length: int, password_start: int, seed: str) -> str:
    required_phrase_length = password_start + password_length

    phrase = seed
    iteration = 1
    while len(phrase) < required_phrase_length:
        phrase = password_generation_step(phrase, iteration)
        iteration += 1
    solution_part_1 = phrase[password_start - 1:password_start - 1 + password_length]
    return solution_part_1


def prepare_lookup_table(required_phrase_length: int):
    phrase_length = 7
    iteration = 1
    while phrase_length < required_phrase_length + iteration:
        iterations_to_ranges[iteration] = range(phrase_length + 1, phrase_length + iteration + 1)
        phrase_length += iteration
        iteration += 1

def get_ancestor_index(index: int)-> int:
    if index < 8:
        return index

    for iteration, rrange in iterations_to_ranges.items():
        if index in rrange:
            break

    origin_iteration = iteration - 1
    distance_to_iteration_end = max(rrange) - index
    return origin_iteration + distance_to_iteration_end

def get_char_by_index(index: int, seed: str) -> str:
    while index > len(seed) - 1:
        index = get_ancestor_index(index)

    return seed[index]



def smart_password_derivation(password_length: int, password_start: int, seed: str) -> str:
    prepare_lookup_table(password_start+password_length)

    password = ""
    #
    # for i in range(0, 40):
    #     print(f"{i=} and {get_ancestor_index(i)=}")
    # print(iterations_to_ranges)

    for i in range(password_start-1, password_start + password_length-1):
        password += get_char_by_index(i, seed)

    return password


if __name__ == "__main__":
    solve(Path("input.txt"))
