# Data Structures & Algorithms Project (Python + PyQt6 UI)

Complete Python 3 implementations, **interactive PyQt6 presentation UI (`DSA Studio`)**, automated tests, visual diagrams, execution screenshots, and formatted technical report covering **Stack ADT**, **Recursion (Tower of Hanoi)**, **Binary Tree Traversals**, **Huffman Coding**, and **Graph Algorithms (Dijkstra & Prim)**.

## Project Structure

```text
DATA_STRUCTURE_PROJECT/
├── gui_app.py                         # Interactive PyQt6 Visualizer (DSA Studio — 5 pages)
├── main.py                            # Default GUI launcher (--all / --cli for terminal)
├── stack_adt.py                       # Reusable generic LIFO Stack ADT
├── problem1_tower_of_hanoi.py         # Problem 1: Recursive Tower of Hanoi using Stack pegs
├── problem2_tree_traversals.py        # Problem 2: 31-node Binary Tree & 4 traversals
├── problem3_huffman_coding.py         # Problem 3: Huffman Coding tree, codes & round-trip check
├── problem4_graphs_dijkstra_prim.py   # Problem 4: Adjacency matrices, Dijkstra & Prim (Fig 1 & 2)
├── generate_diagrams.py               # PyQt6 offscreen diagram & terminal screenshot generator
├── generate_report.py                 # python-docx formatted report generator (Tahoma 10pt)
├── Data_Structures_Project_Report.docx# Printable / soft-copy project report
├── tests/
│   └── test_all_problems.py           # 14-test pytest verification suite (algorithms + GUI)
├── diagrams/                          # High-resolution PNG diagrams (Problems 1–4)
└── screenshots/                       # Console outputs + GUI screenshots (Problems 1–4)
```

## Interactive UI Highlights (`DSA Studio`)

- **Live Speed Control on All 5 Pages**: Every page includes a **Slow → Fast (`1600 ms`–`100 ms`)** speed slider with live millisecond readout that adjusts animation speed immediately during playback.
- **Stack ADT Playground**: Push, Pop, Peek, Clear, `StackUnderflowError` protection, and **Play LIFO Demo** animation.
- **Tower of Hanoi**: Adjustable disk count (`n = 1..7`), Play/Pause, Prev/Next, Reset, live Peg `A`/`B`/`C` stack readouts, and clickable move history.
- **31-Node Binary Tree Traversals**: Switch between Pre-order, In-order, Post-order, and Level-order with live `#1..#31` node visit badges and Stack verification status.
- **Huffman Coding**: Editable symbol frequencies (`a..e`), Play Merges / Prev / Next merge highlighting, code table metrics, and live Encode & Decode round-trip testing.
- **Dijkstra & Prim Graphs**: Switch between **Figure 1 (`A–L`)** and **Figure 2 (`A–J`)**, toggle **Dijkstra** vs. **Prim MST**, pick any **Start** and **End** vertex (via dropdowns or right-click = Start / left-click = End on the canvas), play step-by-step only when **Play** is clicked, and inspect the full **Adjacency Matrix** tab.

## Prerequisites & Setup

- **Interactive Desktop UI (`gui_app.py` / `main.py`)**: Python 3.10+ and `PyQt6` (`pip install PyQt6`).
- **Core CLI Algorithms (`stack_adt.py`, `problem1–4`, `main.py --all`)**: Python standard library only (zero third-party dependencies).
- **Optional (tests & regenerating report/diagrams)**: `pytest`, `python-docx`.

## How to Run

Launch the interactive **DSA Studio** desktop GUI (recommended for live presentation):

```bash
python main.py
```

Or launch directly:

```bash
python gui_app.py
```

Run all problems non-interactively in the terminal:

```bash
python main.py --all
```

Run the interactive terminal menu:

```bash
python main.py --cli
```

Run individual modules:

```bash
python stack_adt.py
python problem1_tower_of_hanoi.py --disks 3
python problem2_tree_traversals.py
python problem3_huffman_coding.py
python problem4_graphs_dijkstra_prim.py
```

Run the automated test suite (algorithms + offscreen GUI tests):

```bash
python -m pytest -v
```

Regenerate diagrams, report, or submission archive:

```bash
python generate_diagrams.py
python generate_report.py
```

## Summary of Results

| Problem | Key Result |
| :--- | :--- |
| **Stack ADT & Problem 1 (Tower of Hanoi)** | Exact `2^n - 1` moves (`7` moves for `n = 3`), enforcing valid disk order on Peg Stacks `A`, `B`, `C`. |
| **Problem 2 (31-Node Binary Tree)** | Pre-order, In-order, Post-order (recursive & Stack-based iterative verified identical), plus Level-order (`[1..31]`). |
| **Problem 3 (Huffman Coding)** | `a: 1000`, `b: 1001`, `c: 101`, `d: 11`, `e: 0`; total encoded length = **96 bits** (30.43% savings over 138 fixed bits). |
| **Problem 4 — Figure 1 (12 vertices, 19 edges)** | Lowest-cost path `A -> L`: **`A -> D -> H -> E -> J -> L`** (**Cost = 20**); Prim's MST Cost = **35**. |
| **Problem 4 — Figure 2 (10 vertices, 19 edges)** | Shortest paths from `A` to all vertices `A..J` (e.g., `A -> F = 23`, `A -> J = 10`); Prim's MST Cost = **42**. |

## GitHub Submission Checklist

1. Fill in your personal details (`[Enter Full Name]`, `[Enter Student ID]`, etc.) on the Title Page of `Data_Structures_Project_Report.docx` (then re-zip if updating the soft copy).
2. Initialize/push this folder to a GitHub repository:
   ```bash
   git init
   git add .
   git commit -m "Complete Data Structures & Algorithms Python project with PyQt6 UI"
   git branch -M main
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```
3. Add your lecturer as a collaborator under **GitHub Repository -> Settings -> Collaborators**.
4. Upload `DATA_STRUCTURE_PROJECT_SUBMISSION.zip` and print `Data_Structures_Project_Report.docx` for the hard-copy submission.
