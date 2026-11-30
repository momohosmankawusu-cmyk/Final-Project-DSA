"""Generate high-resolution PNG diagrams and authentic terminal screenshots.

Uses PyQt6 in offscreen mode so no display server is required and no extra
plotting dependencies need to be installed.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QFontMetrics,
    QGuiApplication,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
)

from problem1_tower_of_hanoi import HanoiMove, solve_tower_of_hanoi
from problem2_tree_traversals import (
    TreeNode,
    build_assignment_tree,
    inorder_recursive,
    levelorder_traversal,
    postorder_recursive,
    preorder_recursive,
)
from problem3_huffman_coding import (
    ASSIGNMENT_FREQUENCIES,
    HuffmanNode,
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
    dijkstra,
    prim_mst,
    reconstruct_path,
)

ROOT_DIR = Path(__file__).resolve().parent
DIAGRAMS_DIR = ROOT_DIR / "diagrams"
SCREENSHOTS_DIR = ROOT_DIR / "screenshots"
FONT_UI = "Tahoma"
FONT_MONO = "Consolas"


def _load_windows_fonts() -> None:
    """Explicitly register Tahoma and Consolas TTF files for Qt offscreen mode."""
    global FONT_UI, FONT_MONO
    fonts_dir = Path(r"C:\Windows\Fonts")
    for fname in ("tahoma.ttf", "tahomabd.ttf"):
        fpath = fonts_dir / fname
        if fpath.exists():
            fid = QFontDatabase.addApplicationFont(str(fpath))
            families = QFontDatabase.applicationFontFamilies(fid)
            if families:
                FONT_UI = families[0]
    for fname in ("consola.ttf", "consolab.ttf"):
        fpath = fonts_dir / fname
        if fpath.exists():
            fid = QFontDatabase.addApplicationFont(str(fpath))
            families = QFontDatabase.applicationFontFamilies(fid)
            if families:
                FONT_MONO = families[0]


def _make_canvas(width: int, height: int, bg: str = "#FFFFFF") -> tuple[QImage, QPainter]:
    image = QImage(width, height, QImage.Format.Format_ARGB32)
    image.fill(QColor(bg))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    return image, painter


def _draw_header(painter: QPainter, width: int, title: str, subtitle: str) -> None:
    painter.setPen(QColor("#0F172A"))
    painter.setFont(QFont("Tahoma", 18, QFont.Weight.Bold))
    painter.drawText(QRectF(24, 16, width - 48, 32), Qt.AlignmentFlag.AlignLeft, title)
    painter.setPen(QColor("#475569"))
    painter.setFont(QFont("Tahoma", 11))
    painter.drawText(QRectF(24, 50, width - 48, 24), Qt.AlignmentFlag.AlignLeft, subtitle)
    painter.setPen(QPen(QColor("#E2E8F0"), 1.5))
    painter.drawLine(24, 80, width - 24, 80)


def _draw_pill(
    painter: QPainter,
    cx: float,
    cy: float,
    text: str,
    bg_color: str,
    fg_color: str,
    border_color: str | None = None,
    font_size: int = 9,
    bold: bool = True,
    pad_x: float = 8,
    pad_y: float = 3,
) -> None:
    font = QFont("Tahoma", font_size, QFont.Weight.Bold if bold else QFont.Weight.Normal)
    painter.setFont(font)
    fm = QFontMetrics(font)
    tw = fm.horizontalAdvance(text)
    th = fm.height()
    rect = QRectF(cx - tw / 2 - pad_x, cy - th / 2 - pad_y, tw + 2 * pad_x, th + 2 * pad_y)
    painter.setBrush(QColor(bg_color))
    if border_color:
        painter.setPen(QPen(QColor(border_color), 1.4))
    else:
        painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(rect, 7, 7)
    painter.setPen(QColor(fg_color))
    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


def render_tower_of_hanoi_diagram() -> Path:
    """Render 8-panel step-by-step Tower of Hanoi diagram for n=3 disks."""
    n = 3
    moves, _ = solve_tower_of_hanoi(n)
    states: list[tuple[str, dict[str, list[int]]]] = [
        ("Initial State", {"A": [3, 2, 1], "B": [], "C": []})
    ]
    for mv in moves:
        states.append(
            (f"Step {mv.step}: Disk {mv.disk} ({mv.source} -> {mv.destination})", mv.peg_states)
        )

    width, height = 1600, 900
    image, p = _make_canvas(width, height)
    _draw_header(
        p,
        width,
        "Problem 1: Tower of Hanoi Step-by-Step Stack Trace (n = 3 Disks)",
        "Each peg behaves as a LIFO Stack; total moves = 2^3 - 1 = 7.",
    )

    cols, rows = 4, 2
    margin_x, top_y = 28, 100
    gap_x, gap_y = 20, 22
    panel_w = (width - 2 * margin_x - (cols - 1) * gap_x) / cols
    panel_h = (height - top_y - 28 - (rows - 1) * gap_y) / rows

    disk_colors = {1: "#38BDF8", 2: "#F59E0B", 3: "#6366F1"}
    disk_widths = {1: 44, 2: 70, 3: 96}

    for idx, (label, peg_map) in enumerate(states):
        col = idx % cols
        row = idx // cols
        px = margin_x + col * (panel_w + gap_x)
        py = top_y + row * (panel_h + gap_y)

        card = QRectF(px, py, panel_w, panel_h)
        p.setBrush(QColor("#F8FAFC"))
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(card, 12, 12)

        # Panel title bar
        p.setBrush(QColor("#1E293B") if idx == 0 else QColor("#0F766E"))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(px + 12, py + 12, panel_w - 24, 34), 8, 8)
        p.setPen(QColor("#FFFFFF"))
        p.setFont(QFont("Tahoma", 11, QFont.Weight.Bold))
        p.drawText(QRectF(px + 12, py + 12, panel_w - 24, 34), Qt.AlignmentFlag.AlignCenter, label)

        base_y = py + panel_h - 54
        peg_top_y = py + 84
        peg_xs = [px + panel_w * 0.2, px + panel_w * 0.5, px + panel_w * 0.8]

        # Base platform
        p.setBrush(QColor("#334155"))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(px + 20, base_y, panel_w - 40, 10), 4, 4)

        for peg_name, peg_x in zip(("A", "B", "C"), peg_xs):
            # Rod
            p.setBrush(QColor("#64748B"))
            p.drawRoundedRect(QRectF(peg_x - 4, peg_top_y, 8, base_y - peg_top_y), 3, 3)

            # Peg label
            p.setPen(QColor("#0F172A"))
            p.setFont(QFont("Tahoma", 11, QFont.Weight.Bold))
            p.drawText(
                QRectF(peg_x - 35, base_y + 14, 70, 26),
                Qt.AlignmentFlag.AlignCenter,
                f"Peg {peg_name}",
            )

            # Disks bottom to top
            stack_items = peg_map[peg_name]
            disk_h = 28
            for level_idx, disk_id in enumerate(stack_items):
                dw = disk_widths[disk_id]
                dy = base_y - (level_idx + 1) * (disk_h + 3)
                d_rect = QRectF(peg_x - dw / 2, dy, dw, disk_h)
                p.setBrush(QColor(disk_colors[disk_id]))
                p.setPen(QPen(QColor("#0F172A"), 1.5))
                p.drawRoundedRect(d_rect, 7, 7)
                p.setPen(QColor("#FFFFFF"))
                p.setFont(QFont("Tahoma", 10, QFont.Weight.Bold))
                p.drawText(d_rect, Qt.AlignmentFlag.AlignCenter, f"D{disk_id}")

    p.end()
    out = DIAGRAMS_DIR / "problem1_tower_of_hanoi.png"
    image.save(str(out))
    return out


def _compute_tree_positions(total_nodes: int = 31) -> dict[int, QPointF]:
    positions: dict[int, QPointF] = {}
    width = 1800
    margin_x = 65
    usable_w = width - 2 * margin_x
    level_ys = [150, 275, 405, 535, 670]

    for idx in range(1, total_nodes + 1):
        depth = idx.bit_length() - 1
        pos_in_level = idx - (1 << depth)
        nodes_in_level = 1 << depth
        step = usable_w / nodes_in_level
        x = margin_x + step * (pos_in_level + 0.5)
        y = level_ys[depth]
        positions[idx] = QPointF(x, y)
    return positions


def render_tree_diagram(
    filename: str,
    title: str,
    subtitle: str,
    order_list: list[int] | None = None,
    accent_color: str = "#2563EB",
) -> Path:
    """Render the 31-node binary tree structure or a numbered traversal diagram."""
    width = 1800
    height = 840 if order_list is not None else 770
    image, p = _make_canvas(width, height)
    _draw_header(p, width, title, subtitle)

    positions = _compute_tree_positions(31)
    visit_rank = {val: i + 1 for i, val in enumerate(order_list)} if order_list else {}

    # Draw edges first
    p.setPen(QPen(QColor("#64748B"), 2.2))
    for i in range(1, 16):
        parent_pt = positions[i]
        for child_idx in (2 * i, 2 * i + 1):
            child_pt = positions[child_idx]
            p.drawLine(parent_pt, child_pt)

    # Draw nodes
    radius = 21
    for i in range(1, 32):
        pt = positions[i]
        depth = i.bit_length() - 1
        rect = QRectF(pt.x() - radius, pt.y() - radius, 2 * radius, 2 * radius)
        fill = "#1E293B" if order_list is None else "#EFF6FF"
        border = "#0F172A" if order_list is None else accent_color
        text_fg = "#FFFFFF" if order_list is None else "#0F172A"
        p.setBrush(QColor(fill))
        p.setPen(QPen(QColor(border), 2.4))
        p.drawEllipse(rect)
        p.setPen(QColor(text_fg))
        p.setFont(QFont("Tahoma", 11, QFont.Weight.Bold))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(i))

        if order_list is not None:
            rank = visit_rank[i]
            badge_y = pt.y() + radius + 16 if depth == 4 else pt.y() - radius - 16
            _draw_pill(
                p,
                pt.x(),
                badge_y,
                f"#{rank}",
                bg_color=accent_color,
                fg_color="#FFFFFF",
                font_size=8,
                pad_x=6,
                pad_y=2,
            )

    if order_list is not None:
        seq_text = "Order: " + " -> ".join(str(v) for v in order_list)
        banner = QRectF(28, height - 86, width - 56, 62)
        p.setBrush(QColor("#F1F5F9"))
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(banner, 10, 10)
        p.setPen(QColor("#0F172A"))
        p.setFont(QFont("Tahoma", 10, QFont.Weight.Bold))
        p.drawText(
            QRectF(42, height - 82, width - 84, 54),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            seq_text,
        )

    p.end()
    out = DIAGRAMS_DIR / filename
    image.save(str(out))
    return out


def render_huffman_diagram() -> Path:
    """Render the Huffman coding binary tree and prefix code summary table."""
    root, _ = build_huffman_tree(ASSIGNMENT_FREQUENCIES)
    codes = generate_codes(root)
    total_bits = calculate_encoded_length(ASSIGNMENT_FREQUENCIES, codes)

    width, height = 1280, 780
    image, p = _make_canvas(width, height)
    _draw_header(
        p,
        width,
        "Problem 3: Huffman Coding Binary Tree & Optimal Prefix Codes",
        "Symbols: a(2), b(4), c(8), d(16), e(16) | Total Encoded Length = 96 bits (30.43% savings over 138 bits)",
    )

    # Compute binary tree layout recursively by leaf x-slots
    leaf_order: list[HuffmanNode] = []

    def _collect_leaves(node: HuffmanNode) -> None:
        if node.is_leaf():
            leaf_order.append(node)
            return
        if node.left:
            _collect_leaves(node.left)
        if node.right:
            _collect_leaves(node.right)

    _collect_leaves(root)
    node_pos: dict[int, QPointF] = {}

    def _assign_pos(node: HuffmanNode, depth: int) -> QPointF:
        y = 145 + depth * 125
        if node.is_leaf():
            idx = leaf_order.index(node)
            x = 190 + idx * 215
            pt = QPointF(x, y)
            node_pos[id(node)] = pt
            return pt
        assert node.left is not None and node.right is not None
        l_pt = _assign_pos(node.left, depth + 1)
        r_pt = _assign_pos(node.right, depth + 1)
        pt = QPointF((l_pt.x() + r_pt.x()) / 2, y)
        node_pos[id(node)] = pt
        return pt

    _assign_pos(root, 0)

    def _draw_edges(node: HuffmanNode) -> None:
        p_pt = node_pos[id(node)]
        for child, bit, color in (
            (node.left, "0", "#0284C7"),
            (node.right, "1", "#D97706"),
        ):
            if child is None:
                continue
            c_pt = node_pos[id(child)]
            p.setPen(QPen(QColor("#475569"), 2.4))
            p.drawLine(p_pt, c_pt)
            mid_x = (p_pt.x() + c_pt.x()) / 2
            mid_y = (p_pt.y() + c_pt.y()) / 2
            _draw_pill(p, mid_x, mid_y, bit, bg_color=color, fg_color="#FFFFFF", font_size=10, pad_x=8, pad_y=2)
            _draw_edges(child)

    _draw_edges(root)

    def _draw_nodes(node: HuffmanNode) -> None:
        pt = node_pos[id(node)]
        if node.is_leaf():
            rect = QRectF(pt.x() - 42, pt.y() - 28, 84, 56)
            p.setBrush(QColor("#DCFCE7"))
            p.setPen(QPen(QColor("#15803D"), 2.4))
            p.drawRoundedRect(rect, 12, 12)
            p.setPen(QColor("#0F172A"))
            p.setFont(QFont("Tahoma", 12, QFont.Weight.Bold))
            p.drawText(QRectF(pt.x() - 42, pt.y() - 24, 84, 26), Qt.AlignmentFlag.AlignCenter, f"'{node.symbol}'")
            p.setFont(QFont("Tahoma", 10))
            p.drawText(QRectF(pt.x() - 42, pt.y() + 2, 84, 22), Qt.AlignmentFlag.AlignCenter, f"freq={node.freq}")
            _draw_pill(
                p,
                pt.x(),
                pt.y() + 46,
                f"code: {codes[node.symbol or '']}",
                bg_color="#1E293B",
                fg_color="#FFFFFF",
                font_size=9,
            )
        else:
            r = 28
            rect = QRectF(pt.x() - r, pt.y() - r, 2 * r, 2 * r)
            p.setBrush(QColor("#EFF6FF"))
            p.setPen(QPen(QColor("#1D4ED8"), 2.4))
            p.drawEllipse(rect)
            p.setPen(QColor("#0F172A"))
            p.setFont(QFont("Tahoma", 12, QFont.Weight.Bold))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(node.freq))
        if node.left:
            _draw_nodes(node.left)
        if node.right:
            _draw_nodes(node.right)

    _draw_nodes(root)

    # Bottom summary box
    summary = (
        f"Codes:  a -> {codes['a']} (2x4=8 bits)   |   b -> {codes['b']} (4x4=16 bits)   |   "
        f"c -> {codes['c']} (8x3=24 bits)   |   d -> {codes['d']} (16x2=32 bits)   |   "
        f"e -> {codes['e']} (16x1=16 bits)   ||   Total = {total_bits} bits"
    )
    box = QRectF(36, height - 74, width - 72, 48)
    p.setBrush(QColor("#F8FAFC"))
    p.setPen(QPen(QColor("#CBD5E1"), 1.5))
    p.drawRoundedRect(box, 10, 10)
    p.setPen(QColor("#0F172A"))
    p.setFont(QFont(FONT_UI, 9, QFont.Weight.Bold))
    p.drawText(box, Qt.AlignmentFlag.AlignCenter, summary)

    p.end()
    out = DIAGRAMS_DIR / "problem3_huffman_tree.png"
    image.save(str(out))
    return out


def _edge_key(u: str, v: str) -> tuple[str, str]:
    return (u, v) if u <= v else (v, u)


def render_graph_diagram(
    filename: str,
    title: str,
    subtitle: str,
    vertices: list[str],
    edges: list[tuple[str, str, int]],
    coords: dict[str, tuple[float, float]],
    mode: str,
    curved_edges: dict[tuple[str, str], tuple[float, float]] | None = None,
) -> Path:
    """Render Figure 1 or Figure 2 highlighting Dijkstra SPT/path or Prim MST."""
    width, height = 1360, 840
    image, p = _make_canvas(width, height)
    _draw_header(p, width, title, subtitle)

    adj = build_adjacency_list(vertices, edges)
    distances, predecessors, _ = dijkstra(vertices, adj, start="A")
    mst_edges, mst_cost, _ = prim_mst(vertices, adj, start="A")

    spt_set = {_edge_key(pred, v) for v, pred in predecessors.items() if pred is not None}
    mst_set = {_edge_key(u, v) for u, v, _ in mst_edges}
    target_path_edges: set[tuple[str, str]] = set()
    if mode == "dijkstra" and "L" in distances:
        al_path = reconstruct_path(predecessors, "A", "L")
        for idx in range(len(al_path) - 1):
            target_path_edges.add(_edge_key(al_path[idx], al_path[idx + 1]))

    curved_edges = curved_edges or {}

    # Draw edges
    for u, v, w in edges:
        ek = _edge_key(u, v)
        x1, y1 = coords[u]
        x2, y2 = coords[v]

        if mode == "dijkstra":
            if ek in target_path_edges:
                pen = QPen(QColor("#DC2626"), 5.0)
                pill_bg, pill_fg, pill_border = "#FEF2F2", "#B91C1C", "#DC2626"
            elif ek in spt_set:
                pen = QPen(QColor("#2563EB"), 3.6)
                pill_bg, pill_fg, pill_border = "#EFF6FF", "#1D4ED8", "#2563EB"
            else:
                pen = QPen(QColor("#CBD5E1"), 2.0)
                pill_bg, pill_fg, pill_border = "#FFFFFF", "#64748B", "#CBD5E1"
        else:
            if ek in mst_set:
                pen = QPen(QColor("#059669"), 4.6)
                pill_bg, pill_fg, pill_border = "#ECFDF5", "#047857", "#059669"
            else:
                pen = QPen(QColor("#CBD5E1"), 2.0)
                pill_bg, pill_fg, pill_border = "#FFFFFF", "#64748B", "#CBD5E1"

        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        if ek in curved_edges:
            cx, cy = curved_edges[ek]
            path = QPainterPath(QPointF(x1, y1))
            path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
            p.drawPath(path)
            lx = 0.25 * x1 + 0.5 * cx + 0.25 * x2
            ly = 0.25 * y1 + 0.5 * cy + 0.25 * y2
        else:
            p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
            lx = (x1 + x2) / 2
            ly = (y1 + y2) / 2

        _draw_pill(
            p,
            lx,
            ly,
            str(w),
            bg_color=pill_bg,
            fg_color=pill_fg,
            border_color=pill_border,
            font_size=10,
            pad_x=6,
            pad_y=2,
        )

    # Draw vertices
    r = 25
    target_nodes = set(reconstruct_path(predecessors, "A", "L")) if (mode == "dijkstra" and "L" in distances) else set()
    for v in vertices:
        vx, vy = coords[v]
        rect = QRectF(vx - r, vy - r, 2 * r, 2 * r)
        if v == "A":
            fill, border, fg = "#0F172A", "#0F172A", "#FFFFFF"
        elif mode == "dijkstra" and v in target_nodes:
            fill, border, fg = "#FEE2E2", "#DC2626", "#991B1B"
        elif mode == "prim":
            fill, border, fg = "#ECFDF5", "#059669", "#065F46"
        else:
            fill, border, fg = "#EFF6FF", "#2563EB", "#1E3A8A"

        p.setBrush(QColor(fill))
        p.setPen(QPen(QColor(border), 2.8))
        p.drawEllipse(rect)
        p.setPen(QColor(fg))
        p.setFont(QFont("Tahoma", 13, QFont.Weight.Bold))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, v)

        if mode == "dijkstra":
            _draw_pill(
                p,
                vx,
                vy - r - 16,
                f"d={int(distances[v])}",
                bg_color="#1E293B",
                fg_color="#FFFFFF",
                font_size=8,
                pad_x=6,
                pad_y=2,
            )

    # Footer legend
    footer = QRectF(28, height - 74, width - 56, 48)
    p.setBrush(QColor("#F8FAFC"))
    p.setPen(QPen(QColor("#CBD5E1"), 1.5))
    p.drawRoundedRect(footer, 10, 10)
    p.setPen(QColor("#0F172A"))
    p.setFont(QFont(FONT_UI, 9, QFont.Weight.Bold))
    if mode == "dijkstra":
        if "L" in distances:
            legend = (
                "Legend: Crimson = Shortest Path A -> L (A -> D -> H -> E -> J -> L, Cost = 20)   |   "
                "Blue = Shortest-Path Tree from A   |   d=... = Minimum cost from A"
            )
        else:
            legend = (
                "Legend: Blue = Dijkstra Shortest-Path Tree from A   |   "
                "Gray = Non-tree edges   |   d=... = Minimum cost from A"
            )
    else:
        legend = (
            f"Legend: Green = Prim's Minimum Spanning Tree ({len(mst_edges)} edges, Total Cost = {mst_cost})   |   "
            "Gray = Unused edges"
        )
    p.drawText(footer, Qt.AlignmentFlag.AlignCenter, legend)

    p.end()
    out = DIAGRAMS_DIR / filename
    image.save(str(out))
    return out


def render_terminal_screenshot(
    script_args: list[str],
    output_filename: str,
    command_display: str,
) -> Path:
    """Run a Python script, capture real stdout, and render a terminal screenshot PNG."""
    proc = subprocess.run(
        [sys.executable, *script_args],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    raw_lines = [f"$ {command_display}", ""] + proc.stdout.rstrip().splitlines()

    font = QFont(FONT_MONO, 10)
    fm = QFontMetrics(font)
    line_h = fm.height() + 4
    max_line_w = max(fm.horizontalAdvance(line) for line in raw_lines) if raw_lines else 600
    width = max(920, min(1480, max_line_w + 72))
    title_bar_h = 44
    height = title_bar_h + len(raw_lines) * line_h + 44

    image, p = _make_canvas(width, height, bg="#0F172A")

    # Terminal title bar
    p.setBrush(QColor("#1E293B"))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRect(QRectF(0, 0, width, title_bar_h))

    for idx, dot_color in enumerate(("#EF4444", "#F59E0B", "#22C55E")):
        p.setBrush(QColor(dot_color))
        p.drawEllipse(QPointF(22 + idx * 20, title_bar_h / 2), 6, 6)

    p.setPen(QColor("#CBD5E1"))
    p.setFont(QFont("Tahoma", 10, QFont.Weight.Bold))
    p.drawText(
        QRectF(95, 0, width - 190, title_bar_h),
        Qt.AlignmentFlag.AlignCenter,
        f"Windows PowerShell - {command_display}",
    )

    p.setFont(font)
    y = title_bar_h + 20
    for idx, line in enumerate(raw_lines):
        if idx == 0:
            p.setPen(QColor("#38BDF8"))
        elif line.startswith("===") or line.startswith("---"):
            p.setPen(QColor("#FBBF24"))
        elif line.startswith("***"):
            p.setPen(QColor("#4ADE80"))
        else:
            p.setPen(QColor("#E2E8F0"))
        p.drawText(26, y + fm.ascent(), line)
        y += line_h

    p.end()
    out = SCREENSHOTS_DIR / output_filename
    image.save(str(out))
    return out


def main() -> None:
    """Generate all diagrams and console screenshots."""
    DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    app = QGuiApplication.instance() or QGuiApplication([])
    _load_windows_fonts()

    root = build_assignment_tree(31)
    generated: list[Path] = [
        render_tower_of_hanoi_diagram(),
        render_tree_diagram(
            "problem2_tree_structure.png",
            "Problem 2: Complete Binary Tree Structure (31 Nodes)",
            "1-indexed binary tree from assignment image: node i has left child 2i and right child 2i + 1.",
        ),
        render_tree_diagram(
            "problem2_preorder.png",
            "Problem 2a: Pre-order Traversal (Root -> Left -> Right)",
            "Visit order badges (#1 to #31) shown on each node.",
            order_list=preorder_recursive(root),
            accent_color="#2563EB",
        ),
        render_tree_diagram(
            "problem2_inorder.png",
            "Problem 2b: In-order Traversal (Left -> Root -> Right)",
            "Visit order badges (#1 to #31) shown on each node.",
            order_list=inorder_recursive(root),
            accent_color="#7C3AED",
        ),
        render_tree_diagram(
            "problem2_postorder.png",
            "Problem 2c: Post-order Traversal (Left -> Right -> Root)",
            "Visit order badges (#1 to #31) shown on each node.",
            order_list=postorder_recursive(root),
            accent_color="#D97706",
        ),
        render_tree_diagram(
            "problem2_levelorder.png",
            "Problem 2d: Level-order Traversal (Breadth-First Queue)",
            "Visit order badges (#1 to #31) shown on each node.",
            order_list=levelorder_traversal(root),
            accent_color="#059669",
        ),
        render_huffman_diagram(),
    ]

    fig1_coords = {
        "A": (210.0, 140.0),
        "B": (650.0, 140.0),
        "C": (1120.0, 140.0),
        "D": (430.0, 315.0),
        "E": (880.0, 315.0),
        "F": (140.0, 495.0),
        "G": (330.0, 495.0),
        "H": (620.0, 495.0),
        "I": (880.0, 495.0),
        "J": (1120.0, 495.0),
        "K": (430.0, 685.0),
        "L": (1120.0, 685.0),
    }

    fig2_coords = {
        "A": (230.0, 145.0),
        "B": (560.0, 145.0),
        "C": (930.0, 145.0),
        "D": (420.0, 325.0),
        "E": (670.0, 325.0),
        "F": (1140.0, 325.0),
        "G": (670.0, 515.0),
        "H": (930.0, 515.0),
        "I": (440.0, 705.0),
        "J": (990.0, 705.0),
    }
    fig2_curves = {("A", "I"): (140.0, 470.0)}

    generated.extend(
        [
            render_graph_diagram(
                "problem4_figure1_dijkstra.png",
                "Problem 4 (Figure 1): Dijkstra's Shortest Paths from Vertex A",
                "12 vertices (A-L), 19 edges. Lowest-cost path A -> L has total cost 20 (A-D-H-E-J-L).",
                FIGURE_1_VERTICES,
                FIGURE_1_EDGES,
                fig1_coords,
                mode="dijkstra",
            ),
            render_graph_diagram(
                "problem4_figure1_prim.png",
                "Problem 4 (Figure 1): Prim's Minimum Spanning Tree (Start = A)",
                "11 MST edges connecting all 12 vertices with total minimum cost = 35.",
                FIGURE_1_VERTICES,
                FIGURE_1_EDGES,
                fig1_coords,
                mode="prim",
            ),
            render_graph_diagram(
                "problem4_figure2_dijkstra.png",
                "Problem 4 (Figure 2): Dijkstra's Shortest Paths from Vertex A",
                "10 vertices (A-J), 19 edges. Shortest paths and minimum distances from vertex A.",
                FIGURE_2_VERTICES,
                FIGURE_2_EDGES,
                fig2_coords,
                mode="dijkstra",
                curved_edges=fig2_curves,
            ),
            render_graph_diagram(
                "problem4_figure2_prim.png",
                "Problem 4 (Figure 2): Prim's Minimum Spanning Tree (Start = A)",
                "9 MST edges connecting all 10 vertices with total minimum cost = 42.",
                FIGURE_2_VERTICES,
                FIGURE_2_EDGES,
                fig2_coords,
                mode="prim",
                curved_edges=fig2_curves,
            ),
        ]
    )

    generated.extend(
        [
            render_terminal_screenshot(
                ["problem1_tower_of_hanoi.py", "--disks", "3"],
                "problem1_output.png",
                "python problem1_tower_of_hanoi.py --disks 3",
            ),
            render_terminal_screenshot(
                ["problem2_tree_traversals.py"],
                "problem2_output.png",
                "python problem2_tree_traversals.py",
            ),
            render_terminal_screenshot(
                ["problem3_huffman_coding.py"],
                "problem3_output.png",
                "python problem3_huffman_coding.py",
            ),
            render_terminal_screenshot(
                ["problem4_graphs_dijkstra_prim.py"],
                "problem4_output.png",
                "python problem4_graphs_dijkstra_prim.py",
            ),
        ]
    )

    for item in generated:
        print(f"Generated: {item.relative_to(ROOT_DIR)}")
    _ = app


if __name__ == "__main__":
    main()
