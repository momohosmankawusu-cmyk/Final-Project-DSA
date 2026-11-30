"""Unified entry point for the Data Structures & Algorithms project.

Default behavior launches the PyQt6 Interactive Visualizer (DSA Studio).
Use --all for non-interactive CLI output or --cli for the terminal menu.
"""

from __future__ import annotations

import argparse
import sys

from problem1_tower_of_hanoi import format_hanoi_solution, solve_tower_of_hanoi
from problem2_tree_traversals import build_assignment_tree, format_tree_report
from problem3_huffman_coding import ASSIGNMENT_FREQUENCIES, format_huffman_report
from problem4_graphs_dijkstra_prim import format_problem4_report
from stack_adt import demo_stack


def run_all(disks: int = 3) -> None:
    """Execute and print the complete output for Stack ADT and Problems 1–4."""
    print(demo_stack())
    print()
    moves, _ = solve_tower_of_hanoi(disks)
    print(format_hanoi_solution(disks, moves))
    print()
    print(format_tree_report(build_assignment_tree(31)))
    print()
    print(format_huffman_report(ASSIGNMENT_FREQUENCIES))
    print()
    print(format_problem4_report())


def interactive_menu() -> None:
    """Present an interactive terminal menu to run individual problems or all at once."""
    while True:
        print("\n=== Data Structures & Algorithms Project ===")
        print("1. Problem 1: Tower of Hanoi (Recursion + Stack)")
        print("2. Problem 2: Binary Tree Traversals (31 Nodes)")
        print("3. Problem 3: Huffman Coding")
        print("4. Problem 4: Dijkstra's & Prim's Algorithms (Figure 1 & Figure 2)")
        print("5. Run All Problems (default n=3 for Tower of Hanoi)")
        print("0. Exit")
        choice = input("Select an option (0-5): ").strip()

        if choice == "1":
            raw = input("Enter number of disks (n >= 1): ").strip()
            try:
                n = int(raw)
                moves, _ = solve_tower_of_hanoi(n)
                print(format_hanoi_solution(n, moves))
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "2":
            print(format_tree_report(build_assignment_tree(31)))
        elif choice == "3":
            print(format_huffman_report(ASSIGNMENT_FREQUENCIES))
        elif choice == "4":
            print(format_problem4_report())
        elif choice == "5":
            run_all(disks=3)
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid selection. Please choose 0-5.")


def main() -> None:
    """Entry point supporting GUI (default), --all, and --cli modes."""
    parser = argparse.ArgumentParser(
        description="Run the Data Structures & Algorithms Python project."
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all problems non-interactively in the terminal and exit.",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Launch the interactive terminal menu instead of the GUI.",
    )
    parser.add_argument(
        "--disks",
        type=int,
        default=3,
        help="Number of disks for Tower of Hanoi when using --all (default: 3).",
    )
    args = parser.parse_args()

    if args.all:
        run_all(disks=args.disks)
        return

    if args.cli:
        interactive_menu()
        return

    try:
        from gui_app import launch_gui
    except ImportError as exc:
        print(
            f"PyQt6 GUI unavailable ({exc}). Falling back to terminal menu.\n"
            "Install PyQt6 or run with --all / --cli.",
            file=sys.stderr,
        )
        interactive_menu()
        return

    sys.exit(launch_gui())


if __name__ == "__main__":
    main()
