"""Problem 1: Tower of Hanoi using Recursion and the Stack ADT.

Takes n (number of disks) and outputs the step-by-step sequence of valid
moves required to transfer all disks from Peg A to Peg C via Peg B.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass

from stack_adt import Stack


@dataclass(frozen=True)
class HanoiMove:
    """Represents a single disk transfer and the resulting peg states."""

    step: int
    disk: int
    source: str
    destination: str
    peg_states: dict[str, list[int]]


def solve_tower_of_hanoi(
    n: int,
    source: str = "A",
    auxiliary: str = "B",
    destination: str = "C",
) -> tuple[list[HanoiMove], dict[str, Stack[int]]]:
    """Solve Tower of Hanoi recursively while maintaining peg Stacks.

    Args:
        n: Positive integer number of disks (disk 1 is smallest, disk n is largest).
        source: Label of the starting peg.
        auxiliary: Label of the helper peg.
        destination: Label of the target peg.

    Returns:
        A tuple containing:
            - Ordered list of HanoiMove records (length 2^n - 1).
            - Final dictionary mapping peg names to their Stack instances.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError(f"Number of disks n must be a positive integer, got {n!r}.")

    pegs: dict[str, Stack[int]] = {
        source: Stack(name=f"Peg {source}", items=list(range(n, 0, -1))),
        auxiliary: Stack(name=f"Peg {auxiliary}"),
        destination: Stack(name=f"Peg {destination}"),
    }
    moves: list[HanoiMove] = []

    def _snapshot() -> dict[str, list[int]]:
        return {peg_name: stack.to_list() for peg_name, stack in pegs.items()}

    def _transfer_single_disk(src: str, dst: str) -> None:
        disk = pegs[src].pop()
        if not pegs[dst].is_empty() and pegs[dst].peek() < disk:
            raise RuntimeError(
                f"Invalid Tower of Hanoi state: cannot place disk {disk} on {pegs[dst].peek()}."
            )
        pegs[dst].push(disk)
        moves.append(
            HanoiMove(
                step=len(moves) + 1,
                disk=disk,
                source=src,
                destination=dst,
                peg_states=_snapshot(),
            )
        )

    def _move_disks(count: int, src: str, aux: str, dst: str) -> None:
        if count == 1:
            _transfer_single_disk(src, dst)
            return
        _move_disks(count - 1, src, dst, aux)
        _transfer_single_disk(src, dst)
        _move_disks(count - 1, aux, src, dst)

    _move_disks(n, source, auxiliary, destination)
    return moves, pegs


def format_hanoi_solution(n: int, moves: list[HanoiMove]) -> str:
    """Format the Tower of Hanoi solution step-by-step with peg stack states."""
    initial_a = list(range(n, 0, -1))
    lines = [
        "============================================================",
        f"PROBLEM 1: TOWER OF HANOI (n = {n} disks)",
        "============================================================",
        f"Initial State -> A: {initial_a}, B: [], C: []",
        "",
        "Step-by-Step Moves:",
    ]
    for move in moves:
        states = move.peg_states
        lines.append(
            f"  Step {move.step:>2}: Move disk {move.disk} from {move.source} -> {move.destination} "
            f"| A: {states['A']}, B: {states['B']}, C: {states['C']}"
        )

    lines.extend(
        [
            "",
            f"Total Moves Required : {len(moves)} (formula: 2^{n} - 1 = {2**n - 1})",
            "Time Complexity      : O(2^n)",
            "Space Complexity     : O(n) recursion call stack & peg stacks",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    """CLI entry point for Tower of Hanoi."""
    parser = argparse.ArgumentParser(description="Solve Tower of Hanoi recursively.")
    parser.add_argument(
        "--disks",
        type=int,
        default=None,
        help="Number of disks (positive integer). Prompts interactively if omitted.",
    )
    args = parser.parse_args()

    if args.disks is not None:
        n = args.disks
    else:
        raw = input("Enter the number of disks (n >= 1): ").strip()
        try:
            n = int(raw)
        except ValueError as exc:
            raise SystemExit(f"Invalid integer input: {raw!r}") from exc

    if n < 1:
        raise SystemExit("Number of disks must be at least 1.")

    moves, _ = solve_tower_of_hanoi(n)
    print(format_hanoi_solution(n, moves))


if __name__ == "__main__":
    main()
