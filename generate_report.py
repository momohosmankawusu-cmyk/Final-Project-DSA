"""Generate the formatted Word report (Data_Structures_Project_Report.docx).

Follows the assignment formatting specification:
  - Font Type   : Tahoma
  - Font Size   : 10 pt (body text)
  - Line Spacing: 1.15
  - Alignment   : Justify (body prose)
"""

from __future__ import annotations

import math
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from PyQt6.QtGui import QImage

from problem1_tower_of_hanoi import solve_tower_of_hanoi
from problem2_tree_traversals import (
    build_assignment_tree,
    inorder_recursive,
    levelorder_traversal,
    postorder_recursive,
    preorder_recursive,
)
from problem3_huffman_coding import (
    ASSIGNMENT_FREQUENCIES,
    build_huffman_tree,
    calculate_encoded_length,
    generate_codes,
)
from problem4_graphs_dijkstra_prim import (
    FIGURE_1_EDGES,
    FIGURE_1_VERTICES,
    FIGURE_2_EDGES,
    FIGURE_2_VERTICES,
    build_adjacency_list,
    build_adjacency_matrix,
    dijkstra,
    prim_mst,
    reconstruct_path,
)

ROOT_DIR = Path(__file__).resolve().parent
REPORT_PATH = ROOT_DIR / "Data_Structures_Project_Report.docx"
DIAGRAMS_DIR = ROOT_DIR / "diagrams"
SCREENSHOTS_DIR = ROOT_DIR / "screenshots"


def _set_run_font(run, size_pt: float = 10, bold: bool = False, italic: bool = False, color: RGBColor | None = None) -> None:
    run.font.name = "Tahoma"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(attr), "Tahoma")


def _configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Tahoma"
    normal.font.size = Pt(10)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r_pr = normal._element.get_or_add_rPr()
    r_fonts = r_pr.get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(attr), "Tahoma")

    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        fr = fp.add_run("Data Structures & Algorithms Project Report (Python)")
        _set_run_font(fr, size_pt=9, color=RGBColor(100, 116, 139))


def _add_body_p(doc: Document, text: str, bold_prefix: str | None = None) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(6)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        _set_run_font(r_pre, size_pt=10, bold=True)
    r = p.add_run(text)
    _set_run_font(r, size_pt=10)


def _add_bullet_p(doc: Document, text: str, bold_prefix: str | None = None) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        _set_run_font(r_pre, size_pt=10, bold=True)
    r = p.add_run(text)
    _set_run_font(r, size_pt=10)


def _add_heading_p(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        size = 13
        color = RGBColor(15, 23, 42)
        p_bdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="3" w:color="2563EB"/></w:pBdr>')
        p._element.get_or_add_pPr().append(p_bdr)
    elif level == 2:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        size = 11.5
        color = RGBColor(30, 58, 138)
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        size = 10.5
        color = RGBColor(15, 118, 110)

    r = p.add_run(text)
    _set_run_font(r, size_pt=size, bold=True, color=color)


def _add_image_with_caption(doc: Document, img_path: Path, caption: str, max_w: float = 6.3, max_h: float = 7.8) -> None:
    img = QImage(str(img_path))
    w_px, h_px = max(1, img.width()), max(1, img.height())
    aspect = h_px / w_px
    width_in = max_w
    if width_in * aspect > max_h:
        width_in = max_h / aspect

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.line_spacing = 1.15
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.space_after = Pt(8)
    r_cap = p_cap.add_run(caption)
    _set_run_font(r_cap, size_pt=9, italic=True, color=RGBColor(71, 85, 105))


def _style_table(table, headers: list[str], rows: list[list[str]], font_size: float = 9.0, center_cols: set[int] | None = None) -> None:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    center_cols = center_cols or set()

    # Borders
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)

    # Header row
    hdr_cells = table.rows[0].cells
    for col_idx, text in enumerate(headers):
        cell = hdr_cells[col_idx]
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="1E293B"/>')
        cell._tc.get_or_add_tcPr().append(shading)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        _set_run_font(r, size_pt=font_size, bold=True, color=RGBColor(255, 255, 255))

    # Data rows
    for row_idx, row_vals in enumerate(rows):
        row_cells = table.add_row().cells
        bg_hex = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(row_vals):
            cell = row_cells[col_idx]
            shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>')
            cell._tc.get_or_add_tcPr().append(shading)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            r = p.add_run(val)
            _set_run_font(r, size_pt=font_size)


def _add_code_block(doc: Document, title: str, code_text: str) -> None:
    _add_heading_p(doc, title, level=3)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>')
    cell._tc.get_or_add_tcPr().append(shading)
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:left w:val="single" w:sz="12" w:space="0" w:color="2563EB"/>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        "</w:tcBorders>"
    )
    cell._tc.get_or_add_tcPr().append(borders)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(code_text.rstrip())
    _set_run_font(r, size_pt=8.5, color=RGBColor(15, 23, 42))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def _build_title_page(doc: Document) -> None:
    for _ in range(3):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(12)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.15
    r_title = p_title.add_run("DATA STRUCTURES AND ALGORITHMS\nPROJECT REPORT")
    _set_run_font(r_title, size_pt=22, bold=True, color=RGBColor(15, 23, 42))

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.line_spacing = 1.15
    p_sub.paragraph_format.space_after = Pt(24)
    r_sub = p_sub.add_run(
        "Python Implementations & Interactive PyQt6 Visualizer for Stack ADT,\n"
        "Tower of Hanoi (Recursion), Binary Tree Traversals, Huffman Coding,\n"
        "and Graph Algorithms (Dijkstra & Prim)"
    )
    _set_run_font(r_sub, size_pt=12, color=RGBColor(37, 99, 235))

    meta_tbl = doc.add_table(rows=1, cols=2)
    meta_rows = [
        ["Module / Course", "[Enter Module Code & Title]"],
        ["Student Name", "[Enter Full Name]"],
        ["Student ID", "[Enter Student ID]"],
        ["Lecturer / Collaborator", "[Enter Lecturer Name & GitHub Handle]"],
        ["GitHub Repository", "[Enter GitHub Repository URL]"],
        ["Submission Date", "[Enter Submission Date]"],
    ]
    _style_table(meta_tbl, ["Project Detail", "Information"], meta_rows, font_size=10.0)
    doc.add_page_break()


def _build_introduction(doc: Document) -> None:
    _add_heading_p(doc, "1. Introduction", level=1)
    _add_body_p(
        doc,
        "This project implements and analyzes four classical problems in data structures and algorithms "
        "using Python 3.13: (1) the recursive Tower of Hanoi puzzle backed by an explicit Last-In, First-Out "
        "(LIFO) Stack Abstract Data Type (ADT), (2) Pre-order, In-order, Post-order, and Level-order "
        "traversals on a 31-node complete binary tree, (3) greedy optimal prefix compression using Huffman "
        "Coding, and (4) single-source shortest path discovery and Minimum Spanning Tree (MST) construction "
        "on two weighted undirected graphs using Dijkstra's and Prim's algorithms."
    )
    _add_body_p(
        doc,
        "Selecting an appropriate data structure directly governs correctness, clarity, and asymptotic "
        "efficiency across these problems:"
    )
    _add_bullet_p(
        doc,
        "Enforces LIFO ordering in O(1) amortized time per push/pop operation. In Problem 1, each peg "
        "behaves as a physical Stack preventing larger disks from resting on smaller ones; in Problem 2, "
        "a Stack eliminates recursion during iterative depth-first tree traversals.",
        bold_prefix="Stack ADT: ",
    )
    _add_bullet_p(
        doc,
        "Decomposes problems into self-similar subproblems using the runtime call stack. For Tower of "
        "Hanoi, moving n disks reduces cleanly to moving n - 1 disks twice plus one base transfer, "
        "yielding the exact minimum 2^n - 1 moves.",
        bold_prefix="Recursion: ",
    )
    _add_bullet_p(
        doc,
        "Models hierarchical parent-child relationships in O(n) traversal time. Depth-first traversals "
        "(Pre-order, In-order, Post-order) exploit stack discipline, while breadth-first Level-order "
        "traversal relies on a FIFO Queue.",
        bold_prefix="Binary Trees & Queues: ",
    )
    _add_bullet_p(
        doc,
        "Maintains the minimum-key element in O(log n) per push/pop. Min-heaps power greedy symbol merging "
        "in Huffman Coding as well as vertex/edge extraction in Dijkstra's and Prim's algorithms.",
        bold_prefix="Priority Queues (Min-Heaps): ",
    )
    _add_bullet_p(
        doc,
        "Represent networks of vertices and weighted edges cleanly. Adjacency matrices provide O(1) "
        "edge-weight lookup for reporting, while adjacency lists enable O((V + E) log V) execution for "
        "Dijkstra's shortest paths and Prim's MST.",
        bold_prefix="Weighted Graphs (Adjacency Matrix & List): ",
    )
    _add_body_p(
        doc,
        "All core algorithmic modules use only Python's standard library for zero-dependency portability "
        "and are presented through an interactive PyQt6 desktop application (DSA Studio in gui_app.py) "
        "with live speed-adjustable animations across all five views. The entire codebase—including "
        "every algorithm and offscreen UI render—is verified by a 14-case pytest test suite, alongside "
        "high-resolution diagrams and execution captures generated directly from the running code."
    )


def _build_problem1(doc: Document) -> None:
    _add_heading_p(doc, "2. Problem Solutions", level=1)
    _add_heading_p(doc, "2.1 Stack ADT & Problem 1: Tower of Hanoi (Recursion)", level=2)
    _add_body_p(
        doc,
        "To satisfy both the Stack ADT requirement and the Tower of Hanoi specification, a reusable "
        "generic Stack class was implemented in stack_adt.py with push, pop, peek, is_empty, size, and "
        "StackUnderflowError protection. In problem1_tower_of_hanoi.py, the three pegs (A, B, and C) are "
        "instantiated as Stack objects. Disks are pushed onto Peg A in descending order (n down to 1) so "
        "disk 1 sits at the top of the stack."
    )
    _add_body_p(
        doc,
        "The recursive algorithm solve_tower_of_hanoi(n, 'A', 'B', 'C') follows three rules: (1) if n == 1, "
        "pop the top disk from source and push it onto destination; (2) otherwise, recursively transfer the "
        "top n - 1 disks from source to auxiliary using destination as helper; (3) transfer disk n from "
        "source to destination while verifying via peek() that no larger disk is ever placed on a smaller "
        "one; and (4) recursively transfer the n - 1 disks from auxiliary to destination. This satisfies "
        "the recurrence T(n) = 2T(n - 1) + 1 with T(1) = 1, giving T(n) = 2^n - 1 moves (O(2^n) time "
        "complexity and O(n) auxiliary space)."
    )

    moves, _ = solve_tower_of_hanoi(3)
    hanoi_rows = [
        [
            str(mv.step),
            f"Disk {mv.disk}",
            f"{mv.source} -> {mv.destination}",
            str(mv.peg_states["A"]),
            str(mv.peg_states["B"]),
            str(mv.peg_states["C"]),
        ]
        for mv in moves
    ]
    tbl = doc.add_table(rows=1, cols=6)
    _style_table(
        tbl,
        ["Step", "Disk", "Move", "Peg A Stack", "Peg B Stack", "Peg C Stack"],
        [["0", "-", "Initial", "[3, 2, 1]", "[]", "[]"]] + hanoi_rows,
        font_size=9.0,
        center_cols={0, 1, 2},
    )
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    _add_image_with_caption(
        doc,
        DIAGRAMS_DIR / "problem1_tower_of_hanoi.png",
        "Figure 1.1: Step-by-step Tower of Hanoi stack states for n = 3 disks (7 total moves).",
    )
    _add_image_with_caption(
        doc,
        SCREENSHOTS_DIR / "problem1_output.png",
        "Figure 1.2: Execution screenshot of problem1_tower_of_hanoi.py for n = 3 disks.",
        max_w=6.0,
    )


def _build_problem2(doc: Document) -> None:
    _add_heading_p(doc, "2.2 Problem 2: Binary Tree Traversals (31 Nodes)", level=2)
    _add_body_p(
        doc,
        "The provided assignment image depicts a 5-level complete binary tree containing 31 nodes numbered "
        "1 through 31, where each internal node i (1 <= i <= 15) has left child 2i and right child 2i + 1. "
        "In problem2_tree_traversals.py, build_assignment_tree(31) constructs this exact linked TreeNode "
        "structure and runs all four standard traversals:"
    )
    _add_bullet_p(doc, "Visits Root, then Left subtree, then Right subtree (recursive and iterative Stack).", bold_prefix="Pre-order: ")
    _add_bullet_p(doc, "Visits Left subtree, then Root, then Right subtree (recursive and iterative Stack).", bold_prefix="In-order: ")
    _add_bullet_p(doc, "Visits Left subtree, then Right subtree, then Root (recursive and two-Stack iterative).", bold_prefix="Post-order: ")
    _add_bullet_p(doc, "Visits nodes level-by-level from top to bottom, left to right, using a collections.deque FIFO Queue.", bold_prefix="Level-order: ")

    root = build_assignment_tree(31)
    trav_rows = [
        ["Pre-order", ", ".join(str(x) for x in preorder_recursive(root))],
        ["In-order", ", ".join(str(x) for x in inorder_recursive(root))],
        ["Post-order", ", ".join(str(x) for x in postorder_recursive(root))],
        ["Level-order", ", ".join(str(x) for x in levelorder_traversal(root))],
    ]
    tbl = doc.add_table(rows=1, cols=2)
    _style_table(tbl, ["Traversal Type", "Exact Visit Order (31 Nodes)"], trav_rows, font_size=9.0)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    _add_image_with_caption(
        doc,
        DIAGRAMS_DIR / "problem2_tree_structure.png",
        "Figure 2.1: Complete 31-node binary tree structure reconstructed from the assignment image.",
    )
    _add_image_with_caption(
        doc,
        DIAGRAMS_DIR / "problem2_preorder.png",
        "Figure 2.2: Pre-order traversal visit sequence (#1 to #31).",
    )
    _add_image_with_caption(
        doc,
        DIAGRAMS_DIR / "problem2_inorder.png",
        "Figure 2.3: In-order traversal visit sequence (#1 to #31).",
    )
    _add_image_with_caption(
        doc,
        DIAGRAMS_DIR / "problem2_postorder.png",
        "Figure 2.4: Post-order traversal visit sequence (#1 to #31).",
    )
    _add_image_with_caption(
        doc,
        DIAGRAMS_DIR / "problem2_levelorder.png",
        "Figure 2.5: Level-order traversal visit sequence (#1 to #31).",
    )
    _add_image_with_caption(
        doc,
        SCREENSHOTS_DIR / "problem2_output.png",
        "Figure 2.6: Execution screenshot of problem2_tree_traversals.py verifying recursive vs. iterative Stack results.",
        max_w=6.2,
    )


def _build_problem3(doc: Document) -> None:
    _add_heading_p(doc, "2.3 Problem 3: Huffman Coding", level=2)
    _add_body_p(
        doc,
        "Given symbols a, b, c, d, and e with frequencies 2, 4, 8, 16, and 16 respectively (total = 46 "
        "symbols), problem3_huffman_coding.py builds an optimal prefix-free binary tree using a min-heap "
        "priority queue (heapq). At each step, the two lowest-frequency nodes are popped and merged into a "
        "parent node whose frequency equals their sum, until one root node remains."
    )

    root, steps = build_huffman_tree(ASSIGNMENT_FREQUENCIES)
    codes = generate_codes(root)
    total_bits = calculate_encoded_length(ASSIGNMENT_FREQUENCIES, codes)

    merge_rows = [
        [
            str(st.step),
            f"{st.left_label} ({st.left_freq}) + {st.right_label} ({st.right_freq})",
            f"{st.merged_label} : {st.merged_freq}",
            ", ".join(f"{lbl}:{fr}" for lbl, fr in st.queue_after),
        ]
        for st in steps
    ]
    tbl_m = doc.add_table(rows=1, cols=4)
    _style_table(
        tbl_m,
        ["Step", "Nodes Popped", "Merged Node", "Min-Heap State After Merge"],
        merge_rows,
        font_size=9.0,
        center_cols={0},
    )
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    _add_body_p(
        doc,
        "Assigning bit '0' to every left edge and '1' to every right edge produces the optimal prefix-free "
        "codes summarized below. Notice that even though 5 symbols require ceil(log2(5)) = 3 bits/symbol "
        "in a fixed-length encoding (46 * 3 = 138 bits), Huffman coding reduces the encoded file length to "
        f"{total_bits} bits (2.0870 bits/symbol), saving 42 bits (30.43% compression)."
    )

    code_rows = []
    for sym in sorted(ASSIGNMENT_FREQUENCIES):
        fr = ASSIGNMENT_FREQUENCIES[sym]
        cd = codes[sym]
        code_rows.append([sym, str(fr), cd, str(len(cd)), str(fr * len(cd))])
    code_rows.append(["TOTAL", "46", "-", "-", f"{total_bits} bits"])

    tbl_c = doc.add_table(rows=1, cols=5)
    _style_table(
        tbl_c,
        ["Symbol", "Frequency", "Huffman Code", "Code Length (bits)", "Total Bits (Freq x Len)"],
        code_rows,
        font_size=9.0,
        center_cols={0, 1, 2, 3, 4},
    )
    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_after = Pt(4)

    _add_image_with_caption(
        doc,
        DIAGRAMS_DIR / "problem3_huffman_tree.png",
        "Figure 3.1: Huffman binary tree with edge bit labels and resulting prefix codes (total = 96 bits).",
    )
    _add_image_with_caption(
        doc,
        SCREENSHOTS_DIR / "problem3_output.png",
        "Figure 3.2: Execution screenshot of problem3_huffman_coding.py showing merge steps and round-trip check.",
        max_w=6.2,
    )


def _matrix_table(doc: Document, vertices: list[str], edges: list[tuple[str, str, int]]) -> None:
    matrix = build_adjacency_matrix(vertices, edges)
    headers = ["V"] + vertices
    rows = []
    for i, v in enumerate(vertices):
        row = [v] + ["∞" if math.isinf(val) else str(int(val)) for val in matrix[i]]
        rows.append(row)
    tbl = doc.add_table(rows=1, cols=len(headers))
    _style_table(tbl, headers, rows, font_size=8.5, center_cols=set(range(len(headers))))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def _add_graph_analysis(
    doc: Document,
    label: str,
    vertices: list[str],
    edges: list[tuple[str, str, int]],
    dijkstra_img: Path,
    prim_img: Path,
    fig_num: int,
) -> None:
    _add_heading_p(doc, f"2.4.{fig_num} {label} Analysis ({len(vertices)} Vertices, {len(edges)} Edges)", level=3)
    _add_body_p(doc, f"Adjacency Matrix for {label} (diagonal entries = 0; non-adjacent pairs = ∞):")
    _matrix_table(doc, vertices, edges)

    adj = build_adjacency_list(vertices, edges)
    distances, predecessors, d_steps = dijkstra(vertices, adj, start="A")
    mst_edges, mst_cost, p_steps = prim_mst(vertices, adj, start="A")

    _add_body_p(
        doc,
        f"Dijkstra's algorithm initializes dist[A] = 0 and all other vertices to ∞, greedily settling the "
        f"unvisited vertex with minimum tentative distance and relaxing its outgoing edges:"
    )
    d_rows = []
    for st in d_steps:
        rel = (
            ", ".join(
                f"{r['neighbor']}: {'∞' if math.isinf(r['old_dist']) else int(r['old_dist'])}->{int(r['new_dist'])}"
                for r in st["relaxations"]
            )
            if st["relaxations"]
            else "No updates"
        )
        d_rows.append([str(st["iteration"]), f"{st['selected']} (dist={st['selected_dist']})", rel])
    tbl_d = doc.add_table(rows=1, cols=3)
    _style_table(tbl_d, ["Iter", "Settled Vertex", "Edge Relaxations"], d_rows, font_size=8.5, center_cols={0})
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    sp_rows = [
        [f"A -> {v}", str(int(distances[v])), " -> ".join(reconstruct_path(predecessors, "A", v))]
        for v in vertices
    ]
    tbl_sp = doc.add_table(rows=1, cols=3)
    _style_table(tbl_sp, ["Target", "Total Cost", "Shortest Path from A"], sp_rows, font_size=9.0, center_cols={0, 1})
    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_after = Pt(4)

    if "L" in distances:
        al_path = " -> ".join(reconstruct_path(predecessors, "A", "L"))
        _add_body_p(
            doc,
            f"The lowest-cost path from vertex A to vertex L in Figure 1 is {al_path} with total cost "
            f"{int(distances['L'])} (4 + 9 + 4 + 2 + 1 = 20).",
            bold_prefix="Lowest Cost Path (A to L): ",
        )
    else:
        _add_body_p(
            doc,
            "Figure 2 contains vertices A through J (10 vertices; vertex L appears only in Figure 1), "
            "and Dijkstra's algorithm yields shortest paths from A to every vertex A..J above.",
            bold_prefix="Figure 2 Vertex Scope: ",
        )

    _add_body_p(
        doc,
        f"Prim's algorithm grows a Minimum Spanning Tree starting from vertex A by repeatedly selecting "
        f"the lightest crossing edge connecting the visited set to an unvisited vertex:"
    )
    p_rows = [
        [str(st["step"]), f"({st['edge'][0]}, {st['edge'][1]})", str(st["edge"][2]), str(st["cumulative_cost"])]
        for st in p_steps
    ]
    tbl_p = doc.add_table(rows=1, cols=4)
    _style_table(
        tbl_p,
        ["Step", "Added MST Edge", "Edge Weight", "Cumulative MST Cost"],
        p_rows,
        font_size=8.5,
        center_cols={0, 1, 2, 3},
    )
    sp3 = doc.add_paragraph()
    sp3.paragraph_format.space_after = Pt(4)

    _add_image_with_caption(
        doc,
        dijkstra_img,
        f"Figure 4.{fig_num}a: {label} Dijkstra shortest-path tree and minimum distances from vertex A.",
    )
    _add_image_with_caption(
        doc,
        prim_img,
        f"Figure 4.{fig_num}b: {label} Prim's Minimum Spanning Tree (total cost = {mst_cost}).",
    )


def _build_problem4(doc: Document) -> None:
    _add_heading_p(doc, "2.4 Problem 4: Dijkstra's & Prim's Algorithms (Figure 1 & Figure 2)", level=2)
    _add_body_p(
        doc,
        "Problem 4 applies both Dijkstra's shortest-path algorithm (from source vertex A) and Prim's "
        "Minimum Spanning Tree (MST) algorithm to the two weighted undirected graphs provided in Figure 1 "
        "and Figure 2. All edge weights were digitized directly from the assignment figures and modeled in "
        "problem4_graphs_dijkstra_prim.py."
    )
    _add_graph_analysis(
        doc,
        "Figure 1",
        FIGURE_1_VERTICES,
        FIGURE_1_EDGES,
        DIAGRAMS_DIR / "problem4_figure1_dijkstra.png",
        DIAGRAMS_DIR / "problem4_figure1_prim.png",
        fig_num=1,
    )
    _add_graph_analysis(
        doc,
        "Figure 2",
        FIGURE_2_VERTICES,
        FIGURE_2_EDGES,
        DIAGRAMS_DIR / "problem4_figure2_dijkstra.png",
        DIAGRAMS_DIR / "problem4_figure2_prim.png",
        fig_num=2,
    )
    _add_image_with_caption(
        doc,
        SCREENSHOTS_DIR / "problem4_output.png",
        "Figure 4.3: Full execution screenshot of problem4_graphs_dijkstra_prim.py for Figure 1 and Figure 2.",
        max_w=5.8,
        max_h=8.6,
    )


def _build_gui_section(doc: Document) -> None:
    _add_heading_p(doc, "2.5 Interactive Presentation UI (DSA Studio — PyQt6)", level=2)
    _add_body_p(
        doc,
        "To make live demonstration and explanation clear during presentation, a dedicated dark-slate "
        "PyQt6 desktop application (gui_app.py) was built on top of the core Python modules and wired "
        "as the default entry point in main.py. Every view provides Play/Pause, step-by-step Prev/Next "
        "scrubbing, and a live Slow -> Fast speed slider (1600 ms down to 100 ms) that updates timer "
        "intervals without pausing playback:"
    )
    _add_bullet_p(
        doc,
        "Visualizes LIFO push, pop, peek, index positions, TOP indicator, StackUnderflowError handling, "
        "and an animated Play LIFO Demo with adjustable speed.",
        bold_prefix="Stack ADT Playground: ",
    )
    _add_bullet_p(
        doc,
        "Animates disks 1..n (n = 1..7) across Pegs A, B, and C with live stack snapshots and clickable "
        "move history.",
        bold_prefix="Tower of Hanoi View: ",
    )
    _add_bullet_p(
        doc,
        "Switches among Pre-order, In-order, Post-order, and Level-order on the 31-node tree with "
        "live #1..#31 visit badges and highlighted active node.",
        bold_prefix="Binary Tree Traversals View: ",
    )
    _add_bullet_p(
        doc,
        "Supports editable symbol frequencies, animated priority-queue merge highlighting, code table "
        "metrics, and a live Encode & Decode verification box.",
        bold_prefix="Huffman Coding View: ",
    )
    _add_bullet_p(
        doc,
        "Supports switching between Figure 1 (A–L) and Figure 2 (A–J), toggling Dijkstra vs. Prim MST, "
        "selecting any Start and End vertex (via dropdowns or right-clicking/left-clicking nodes directly "
        "on the canvas), manual Play/Next/Show Final playback, and viewing the full Adjacency Matrix tab.",
        bold_prefix="Dijkstra & Prim Graphs View: ",
    )

    gui_shots = [
        ("gui_stack.png", "Figure 5.1: DSA Studio — Interactive Stack ADT Playground with live LIFO demo & speed control."),
        ("gui_hanoi.png", "Figure 5.2: DSA Studio — Tower of Hanoi animated peg stacks and move history."),
        ("gui_tree.png", "Figure 5.3: DSA Studio — 31-Node Binary Tree Traversal step-by-step visualizer."),
        ("gui_huffman.png", "Figure 5.4: DSA Studio — Huffman Coding tree, merge playback, and live codec tester."),
        ("gui_graph_fig1.png", "Figure 5.5: DSA Studio — Figure 1 Dijkstra shortest path (A -> L = 20) with Start/End selectors."),
        ("gui_graph_fig2.png", "Figure 5.6: DSA Studio — Figure 2 Prim's Minimum Spanning Tree (total cost = 42)."),
    ]
    for fname, cap in gui_shots:
        _add_image_with_caption(doc, SCREENSHOTS_DIR / fname, cap, max_w=6.2)


def _build_conclusion(doc: Document) -> None:
    _add_heading_p(doc, "3. Conclusion", level=1)
    _add_body_p(
        doc,
        "Completing this project reinforced how foundational abstract data types directly power classical "
        "algorithms. Implementing the Stack ADT from scratch clarified both its role in enforcing valid "
        "disk placement during recursive Tower of Hanoi execution and its utility in replacing implicit "
        "call-stack recursion during iterative Pre-order, In-order, and Post-order tree traversals."
    )
    _add_body_p(
        doc,
        "Working through Huffman Coding demonstrated how greedy min-heap merges minimize expected codeword "
        "length (compressing 46 symbols from 138 fixed bits down to 96 bits, a 30.43% reduction) while "
        "preserving unambiguous prefix-free decoding. Likewise, comparing Dijkstra's algorithm and Prim's "
        "algorithm on Figure 1 and Figure 2 highlighted an essential distinction: Dijkstra minimizes "
        "cumulative path distance from a single source (A -> L = 20), whereas Prim minimizes total tree "
        "edge weight across all vertices (MST = 35 in Figure 1, 42 in Figure 2)."
    )
    _add_body_p(
        doc,
        "Key technical challenges resolved during development included handling equal-frequency tie-breaking "
        "deterministically in Huffman heap merges, carefully transcribing dense 19-edge graph figures into "
        "symmetric adjacency matrices verified against an independent Kruskal MST solver, recording per-step "
        "predecessor snapshots in Dijkstra so the PyQt6 UI animates evolving shortest-path trees cleanly for "
        "arbitrary Start/End pairs, and maintaining a 14-case automated pytest suite covering both the core "
        "algorithms and offscreen GUI rendering."
    )


def _build_appendices(doc: Document) -> None:
    doc.add_page_break()
    _add_heading_p(doc, "4. Appendices: Python Source Code & Key Section Explanations", level=1)
    modules = [
        (
            "Appendix A: stack_adt.py (Generic LIFO Stack ADT)",
            "Defines StackUnderflowError and the generic Stack[T] class with O(1) push, pop, peek, "
            "is_empty, size, and snapshot helpers used in Problems 1 and 2.",
            ROOT_DIR / "stack_adt.py",
        ),
        (
            "Appendix B: problem1_tower_of_hanoi.py (Recursive Tower of Hanoi)",
            "Models pegs A, B, and C as Stack instances, validates the smaller-on-larger invariant at "
            "every transfer, records HanoiMove snapshots, and supports CLI or interactive disk counts.",
            ROOT_DIR / "problem1_tower_of_hanoi.py",
        ),
        (
            "Appendix C: problem2_tree_traversals.py (31-Node Binary Tree Traversals)",
            "Builds the 31-node binary tree (2i, 2i+1) and verifies identical outputs between recursive "
            "and Stack-based iterative traversals alongside Queue-based Level-order traversal.",
            ROOT_DIR / "problem2_tree_traversals.py",
        ),
        (
            "Appendix D: problem3_huffman_coding.py (Huffman Compression & Round-Trip)",
            "Uses heapq with deterministic tie-breaking to construct the Huffman tree, logs every merge "
            "step, computes prefix codes (96 bits total), and validates lossless encoding/decoding.",
            ROOT_DIR / "problem3_huffman_coding.py",
        ),
        (
            "Appendix E: problem4_graphs_dijkstra_prim.py (Dijkstra & Prim on Figures 1 & 2)",
            "Encodes Figure 1 (12 vertices, 19 edges) and Figure 2 (10 vertices, 19 edges), prints "
            "adjacency matrices, runs step-by-step Dijkstra (with per-step predecessor snapshots) and Prim "
            "algorithms, and reports shortest paths including A -> L.",
            ROOT_DIR / "problem4_graphs_dijkstra_prim.py",
        ),
        (
            "Appendix F: main.py (Unified GUI & CLI Project Launcher)",
            "Launches the PyQt6 interactive visualizer (gui_app.py) by default, and supports --all for "
            "non-interactive terminal output or --cli for the interactive text menu.",
            ROOT_DIR / "main.py",
        ),
    ]
    for title, summary, fpath in modules:
        _add_body_p(doc, summary, bold_prefix="Overview: ")
        _add_code_block(doc, title, fpath.read_text(encoding="utf-8"))

    _add_heading_p(doc, "Appendix G: gui_app.py (Interactive PyQt6 Visualizer Architecture)", level=3)
    _add_body_p(
        doc,
        "The complete PyQt6 presentation interface resides in gui_app.py in the repository. Its "
        "architecture separates rendering from algorithmic logic by importing directly from Appendices A–E "
        "across five modular pages inside MainWindow:"
    )
    gui_rows = [
        ["StackPage & StackCanvas", "Interactive LIFO container, Push/Pop/Peek/Clear, Play LIFO Demo, live speed slider."],
        ["HanoiPage & HanoiCanvas", "Peg A/B/C disk animations (n=1..7), step scrubber, clickable move history, speed slider."],
        ["TreePage & TreeCanvas", "31-node tree with Pre/In/Post/Level-order toggles, #1..#31 badges, speed slider."],
        ["HuffmanPage & HuffmanCanvas", "Editable symbol frequencies, merge playback, code table, live Encode/Decode tester."],
        ["GraphPage & GraphCanvas", "Figure 1 & 2, Dijkstra & Prim, Start/End selectors + mouse click, Adjacency Matrix tab."],
        ["_make_speed_control()", "Shared Slow -> Fast (1600 ms to 100 ms) slider updating QTimer intervals live."],
    ]
    tbl_gui = doc.add_table(rows=1, cols=2)
    _style_table(tbl_gui, ["GUI Component", "Responsibility"], gui_rows, font_size=9.0)


def main() -> None:
    """Assemble and save Data_Structures_Project_Report.docx."""
    doc = Document()
    _configure_styles(doc)
    _build_title_page(doc)
    _build_introduction(doc)
    _build_problem1(doc)
    _build_problem2(doc)
    _build_problem3(doc)
    _build_problem4(doc)
    _build_gui_section(doc)
    _build_conclusion(doc)
    _build_appendices(doc)
    doc.save(str(REPORT_PATH))
    print(f"Saved report: {REPORT_PATH.name} ({REPORT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
