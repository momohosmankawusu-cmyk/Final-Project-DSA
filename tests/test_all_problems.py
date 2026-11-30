"""Automated verification suite for Stack ADT and Problems 1–4."""

from __future__ import annotations

import math
import os

import pytest

from problem1_tower_of_hanoi import solve_tower_of_hanoi
from problem2_tree_traversals import (
    build_assignment_tree,
    inorder_iterative,
    inorder_recursive,
    levelorder_traversal,
    postorder_iterative,
    postorder_recursive,
    preorder_iterative,
    preorder_recursive,
)
from problem3_huffman_coding import (
    ASSIGNMENT_FREQUENCIES,
    build_huffman_tree,
    calculate_encoded_length,
    decode_bits,
    encode_text,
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
from stack_adt import Stack, StackUnderflowError


def _kruskal_mst_cost(vertices: list[str], edges: list[tuple[str, str, int]]) -> int:
    """Independent MST reference implementation using Kruskal's algorithm."""
    parent = {v: v for v in vertices}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            total += w
    return total


def test_stack_adt_operations() -> None:
    s: Stack[int] = Stack(name="TestStack")
    assert s.is_empty()
    assert s.size() == 0
    assert len(s) == 0

    with pytest.raises(StackUnderflowError):
        s.pop()
    with pytest.raises(StackUnderflowError):
        s.peek()

    s.push(10)
    s.push(20)
    s.push(30)
    assert not s.is_empty()
    assert s.size() == 3
    assert s.peek() == 30
    assert s.to_list() == [10, 20, 30]
    assert s.pop() == 30
    assert s.pop() == 20
    assert s.pop() == 10
    assert s.is_empty()


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_tower_of_hanoi(n: int) -> None:
    moves, pegs = solve_tower_of_hanoi(n)
    assert len(moves) == (2**n - 1)
    assert pegs["A"].is_empty()
    assert pegs["B"].is_empty()
    assert pegs["C"].to_list() == list(range(n, 0, -1))


def test_tower_of_hanoi_invalid_input() -> None:
    with pytest.raises(ValueError):
        solve_tower_of_hanoi(0)
    with pytest.raises(ValueError):
        solve_tower_of_hanoi(-3)


def test_binary_tree_traversals() -> None:
    root = build_assignment_tree(31)

    expected_preorder = [
        1, 2, 4, 8, 16, 17, 9, 18, 19, 5, 10, 20, 21, 11, 22, 23,
        3, 6, 12, 24, 25, 13, 26, 27, 7, 14, 28, 29, 15, 30, 31,
    ]
    expected_inorder = [
        16, 8, 17, 4, 18, 9, 19, 2, 20, 10, 21, 5, 22, 11, 23, 1,
        24, 12, 25, 6, 26, 13, 27, 3, 28, 14, 29, 7, 30, 15, 31,
    ]
    expected_postorder = [
        16, 17, 8, 18, 19, 9, 4, 20, 21, 10, 22, 23, 11, 5, 2,
        24, 25, 12, 26, 27, 13, 6, 28, 29, 14, 30, 31, 15, 7, 3, 1,
    ]
    expected_levelorder = list(range(1, 32))

    assert preorder_recursive(root) == expected_preorder
    assert preorder_iterative(root) == expected_preorder
    assert inorder_recursive(root) == expected_inorder
    assert inorder_iterative(root) == expected_inorder
    assert postorder_recursive(root) == expected_postorder
    assert postorder_iterative(root) == expected_postorder
    assert levelorder_traversal(root) == expected_levelorder


def test_huffman_coding() -> None:
    root, steps = build_huffman_tree(ASSIGNMENT_FREQUENCIES)
    codes = generate_codes(root)

    assert len(steps) == len(ASSIGNMENT_FREQUENCIES) - 1
    assert calculate_encoded_length(ASSIGNMENT_FREQUENCIES, codes) == 96

    # Verify prefix-free property
    code_values = list(codes.values())
    for i, c1 in enumerate(code_values):
        for j, c2 in enumerate(code_values):
            if i != j:
                assert not c1.startswith(c2)

    # Verify lossless round-trip
    sample = "a" * 2 + "b" * 4 + "c" * 8 + "d" * 16 + "e" * 16
    bitstring = encode_text(sample, codes)
    assert len(bitstring) == 96
    assert decode_bits(bitstring, root) == sample


@pytest.mark.parametrize(
    ("vertices", "edges"),
    [
        (FIGURE_1_VERTICES, FIGURE_1_EDGES),
        (FIGURE_2_VERTICES, FIGURE_2_EDGES),
    ],
)
def test_adjacency_matrix_properties(
    vertices: list[str], edges: list[tuple[str, str, int]]
) -> None:
    assert len(edges) == 19
    matrix = build_adjacency_matrix(vertices, edges)
    n = len(vertices)
    assert len(matrix) == n
    for i in range(n):
        assert matrix[i][i] == 0.0
        for j in range(n):
            assert matrix[i][j] == matrix[j][i]
    finite_undirected_edges = sum(
        1 for i in range(n) for j in range(i + 1, n) if not math.isinf(matrix[i][j])
    )
    assert finite_undirected_edges == 19


def test_figure_1_dijkstra_and_prim() -> None:
    adj = build_adjacency_list(FIGURE_1_VERTICES, FIGURE_1_EDGES)
    distances, predecessors, _ = dijkstra(FIGURE_1_VERTICES, adj, start="A")

    expected_distances = {
        "A": 0, "B": 12, "C": 14, "D": 4, "E": 17, "F": 8,
        "G": 7, "H": 13, "I": 16, "J": 19, "K": 10, "L": 20,
    }
    assert {k: int(v) for k, v in distances.items()} == expected_distances
    assert reconstruct_path(predecessors, "A", "L") == ["A", "D", "H", "E", "J", "L"]

    mst_edges, mst_cost, _ = prim_mst(FIGURE_1_VERTICES, adj, start="A")
    assert len(mst_edges) == len(FIGURE_1_VERTICES) - 1
    assert mst_cost == 35
    assert mst_cost == _kruskal_mst_cost(FIGURE_1_VERTICES, FIGURE_1_EDGES)


def test_figure_2_dijkstra_and_prim() -> None:
    adj = build_adjacency_list(FIGURE_2_VERTICES, FIGURE_2_EDGES)
    distances, _, _ = dijkstra(FIGURE_2_VERTICES, adj, start="A")

    expected_distances = {
        "A": 0, "B": 2, "C": 5, "D": 7, "E": 11,
        "F": 23, "G": 11, "H": 18, "I": 9, "J": 10,
    }
    assert {k: int(v) for k, v in distances.items()} == expected_distances

    mst_edges, mst_cost, _ = prim_mst(FIGURE_2_VERTICES, adj, start="A")
    assert len(mst_edges) == len(FIGURE_2_VERTICES) - 1
    assert mst_cost == 42
    assert mst_cost == _kruskal_mst_cost(FIGURE_2_VERTICES, FIGURE_2_EDGES)


def test_gui_app_all_pages() -> None:
    """Offscreen smoke test exercising all 5 interactive PyQt6 pages."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication
    from gui_app import APP_STYLESHEET, MainWindow, ensure_fonts_loaded

    app = QApplication.instance() or QApplication([])
    ensure_fonts_loaded()
    app.setStyleSheet(APP_STYLESHEET)

    win = MainWindow()
    win.show()
    app.processEvents()

    # 0. Stack ADT Page
    win.switch_page(0)
    sp = win.stack_page
    sp.input_edit.setText("TestItem")
    sp.on_push()
    assert sp.stack.peek() == "TestItem"
    assert sp.stack.pop() == "TestItem"
    sp.on_clear()
    sp.on_pop()  # triggers StackUnderflowError safely without crashing
    assert "StackUnderflowError" in sp.log_list.item(0).text()
    app.processEvents()
    assert not win.grab().isNull()

    # 1. Tower of Hanoi Page
    win.switch_page(1)
    hp = win.hanoi_page
    hp.spin_n.setValue(4)
    assert len(hp.moves) == 15
    hp.step_next()
    assert hp.step_idx == 1
    hp.step_prev()
    assert hp.step_idx == 0
    hp.reset_steps()
    app.processEvents()
    assert not win.grab().isNull()

    # 2. Binary Tree Page
    win.switch_page(2)
    tp = win.tree_page
    for mode in ("Pre-order", "In-order", "Post-order", "Level-order"):
        tp.set_mode(mode)
        tp.show_all()
        assert tp.visited_count == 31
        assert len(tp.traversals[mode]) == 31
    app.processEvents()
    assert not win.grab().isNull()

    # 3. Huffman Page
    win.switch_page(3)
    huf = win.huffman_page
    assert huf.lbl_enc_bits.text() == "96 bits"
    huf.test_input.setText("aabbccdee")
    huf._run_codec_test()
    assert "Match=True" in huf.codec_out.text()
    app.processEvents()
    assert not win.grab().isNull()

    # 4. Graph Page (Figure 1 & Figure 2, Dijkstra & Prim, Start & End selection)
    win.switch_page(4)
    gp = win.graph_page
    assert not gp.timer.isActive()  # does not auto-play until Play is clicked
    gp._load_figure("Figure 1")
    assert not gp.timer.isActive()
    gp.show_final()
    assert gp.matrix_table.rowCount() == 12
    assert gp.matrix_table.columnCount() == 12
    assert gp.lbl_kpi_mst.text() == "35"
    assert gp.lbl_kpi_cost.text() == "20"
    app.processEvents()
    assert not win.grab().isNull()

    # Custom Start & End vertices update distances without auto-playing; Play starts timer
    gp.start_combo.setCurrentText("B")
    gp.target_combo.setCurrentText("K")
    assert gp.start_vertex == "B"
    assert not gp.timer.isActive()
    assert gp.lbl_kpi_cost_title is not None
    assert gp.lbl_kpi_cost_title.text() == "B -> K Cost"
    assert gp.lbl_kpi_cost.text() == "14"
    gp.toggle_play()
    assert gp.timer.isActive()
    gp.toggle_play()
    assert not gp.timer.isActive()

    gp._set_algo("Prim")
    assert not gp.timer.isActive()
    gp.show_final()
    assert gp.p_cost == 35

    gp._load_figure("Figure 2")
    assert not gp.timer.isActive()
    gp.show_final()
    assert gp.matrix_table.rowCount() == 10
    assert gp.matrix_table.columnCount() == 10
    assert gp.lbl_kpi_mst.text() == "42"
    assert gp.p_cost == 42
    app.processEvents()
    assert not win.grab().isNull()

    # Verify live speed adjustment across all 5 pages
    for page in (sp, hp, tp, huf, gp):
        page.speed_slider.setValue(1400)  # fast end -> 300 ms
        assert page.lbl_speed.text() == "300 ms"
        assert page._get_interval() == 300

    sp.toggle_play()
    assert sp.timer.isActive()
    sp.speed_slider.setValue(1200)  # 500 ms live update while playing
    assert sp.timer.interval() == 500
    sp.toggle_play()
    assert not sp.timer.isActive()

    huf.toggle_play()
    assert huf.timer.isActive()
    huf.speed_slider.setValue(1100)  # 600 ms live update while playing
    assert huf.timer.interval() == 600
    huf.toggle_play()
    assert not huf.timer.isActive()

    # Verify Light / Dark mode toggle
    import gui_app

    assert gui_app.CURRENT_THEME == "dark"
    win.toggle_theme()
    assert gui_app.CURRENT_THEME == "light"
    assert win.btn_theme.text() == "Dark Mode"
    app.processEvents()
    assert not win.grab().isNull()
    win.toggle_theme()
    assert gui_app.CURRENT_THEME == "dark"
    assert win.btn_theme.text() == "Light Mode"

    win.close()
    app.processEvents()
