"""DSA Studio — Interactive PyQt6 Visualizer for the Data Structures Project.

Provides a modern dark-slate presentation UI covering:
  1. Stack ADT Playground
  2. Problem 1: Tower of Hanoi (Recursion + Stack Pegs)
  3. Problem 2: 31-Node Binary Tree Traversals (Pre/In/Post/Level-order)
  4. Problem 3: Huffman Coding (Step-by-step Merge + Live Encode/Decode)
  5. Problem 4: Dijkstra's Shortest Path & Prim's MST (Figure 1 & Figure 2)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QFontMetrics,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)
from PyQt6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QSlider,
    QSpinBox,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from problem1_tower_of_hanoi import HanoiMove, solve_tower_of_hanoi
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
    HuffmanNode,
    MergeStep,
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

FONT_UI = "Tahoma"
FONT_MONO = "Consolas"
_FONTS_LOADED = False


def ensure_fonts_loaded() -> None:
    """Register Windows TTF fonts so both desktop and offscreen modes render crisply."""
    global FONT_UI, FONT_MONO, _FONTS_LOADED
    if _FONTS_LOADED:
        return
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
    _FONTS_LOADED = True


THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "canvas_bg": "#0B1221",
        "banner_bg": "#172554",
        "banner_fg": "#93C5FD",
        "banner_bd": "#3B82F6",
        "banner_idle_bg": "#1E293B",
        "banner_idle_fg": "#E2E8F0",
        "banner_idle_bd": "#475569",
        "banner_ok_bg": "#064E3B",
        "banner_ok_fg": "#6EE7B7",
        "banner_ok_bd": "#10B981",
        "muted_stroke": "#475569",
        "muted_text": "#64748B",
        "empty_text": "#475569",
        "platform": "#334155",
        "rod": "#475569",
        "peg_label": "#CBD5E1",
        "stack_border": "#94A3B8",
        "node_unvisited_bg": "#111C33",
        "node_unvisited_bd": "#475569",
        "node_unvisited_fg": "#94A3B8",
        "node_visited_bg": "#1E3A8A",
        "node_visited_fg": "#F8FAFC",
        "edge_unvisited": "#334155",
        "edge_pill_bg": "#0F172A",
        "edge_pill_fg": "#94A3B8",
        "edge_pill_bd": "#334155",
        "spt_pill_bg": "#172554",
        "spt_pill_fg": "#93C5FD",
        "target_pill_bg": "#450A0A",
        "target_pill_fg": "#FCA5A5",
        "relax_pill_bg": "#451A03",
        "relax_pill_fg": "#FDE68A",
        "mst_pill_bg": "#064E3B",
        "mst_pill_fg": "#6EE7B7",
        "dist_bg": "#1E293B",
        "dist_fg": "#38BDF8",
        "dist_bd": "#334155",
        "dist_inf_bg": "#0F172A",
        "dist_inf_fg": "#64748B",
        "target_row_bg": "#450A0A",
        "target_row_fg": "#FCA5A5",
        "matrix_edge_fg": "#38BDF8",
        "prim_step_fg": "#6EE7B7",
        "code_pill_bg": "#1E293B",
        "code_pill_fg": "#38BDF8",
        "huff_leaf_bg": "#064E3B",
        "huff_leaf_fg": "#FFFFFF",
        "huff_leaf_sub": "#A7F3D0",
        "huff_int_bg": "#1E3A8A",
        "huff_int_fg": "#FFFFFF",
        "huff_hi_bg": "#78350F",
        "huff_hi_fg": "#FFFFFF",
        "top_pill_bg": "#065F46",
        "top_pill_fg": "#6EE7B7",
        "top_pill_bd": "#10B981",
    },
    "light": {
        "canvas_bg": "#FFFFFF",
        "banner_bg": "#EFF6FF",
        "banner_fg": "#1D4ED8",
        "banner_bd": "#3B82F6",
        "banner_idle_bg": "#F1F5F9",
        "banner_idle_fg": "#0F172A",
        "banner_idle_bd": "#94A3B8",
        "banner_ok_bg": "#ECFDF5",
        "banner_ok_fg": "#047857",
        "banner_ok_bd": "#10B981",
        "muted_stroke": "#64748B",
        "muted_text": "#475569",
        "empty_text": "#94A3B8",
        "platform": "#334155",
        "rod": "#64748B",
        "peg_label": "#0F172A",
        "stack_border": "#475569",
        "node_unvisited_bg": "#F1F5F9",
        "node_unvisited_bd": "#64748B",
        "node_unvisited_fg": "#334155",
        "node_visited_bg": "#DBEAFE",
        "node_visited_fg": "#0F172A",
        "edge_unvisited": "#CBD5E1",
        "edge_pill_bg": "#FFFFFF",
        "edge_pill_fg": "#475569",
        "edge_pill_bd": "#CBD5E1",
        "spt_pill_bg": "#EFF6FF",
        "spt_pill_fg": "#1D4ED8",
        "target_pill_bg": "#FEF2F2",
        "target_pill_fg": "#B91C1C",
        "relax_pill_bg": "#FFFBEB",
        "relax_pill_fg": "#B45309",
        "mst_pill_bg": "#ECFDF5",
        "mst_pill_fg": "#047857",
        "dist_bg": "#1E293B",
        "dist_fg": "#FFFFFF",
        "dist_bd": "#1E293B",
        "dist_inf_bg": "#F1F5F9",
        "dist_inf_fg": "#64748B",
        "target_row_bg": "#FEE2E2",
        "target_row_fg": "#991B1B",
        "matrix_edge_fg": "#1D4ED8",
        "prim_step_fg": "#047857",
        "code_pill_bg": "#1E293B",
        "code_pill_fg": "#FFFFFF",
        "huff_leaf_bg": "#DCFCE7",
        "huff_leaf_fg": "#0F172A",
        "huff_leaf_sub": "#166534",
        "huff_int_bg": "#EFF6FF",
        "huff_int_fg": "#0F172A",
        "huff_hi_bg": "#FEF3C7",
        "huff_hi_fg": "#92400E",
        "top_pill_bg": "#ECFDF5",
        "top_pill_fg": "#047857",
        "top_pill_bd": "#10B981",
    },
}

CURRENT_THEME = "dark"


def get_theme() -> dict[str, str]:
    """Return the active theme color dictionary."""
    return THEMES[CURRENT_THEME]


def get_stylesheet(theme_name: str = "dark") -> str:
    """Build the full Qt stylesheet for dark or light mode."""
    if theme_name == "light":
        c = {
            "win_bg": "#F1F5F9",
            "sidebar_bg": "#FFFFFF",
            "sidebar_bd": "#CBD5E1",
            "card_bg": "#FFFFFF",
            "card_bd": "#CBD5E1",
            "subcard_bg": "#F8FAFC",
            "text": "#0F172A",
            "label": "#1E293B",
            "muted": "#475569",
            "nav_fg": "#475569",
            "nav_hover_bg": "#F1F5F9",
            "nav_hover_fg": "#0F172A",
            "btn_bg": "#F8FAFC",
            "btn_fg": "#0F172A",
            "btn_bd": "#CBD5E1",
            "btn_hover": "#E2E8F0",
            "btn_hover_bd": "#94A3B8",
            "btn_press": "#CBD5E1",
            "input_bg": "#FFFFFF",
            "input_fg": "#0F172A",
            "input_bd": "#CBD5E1",
            "list_bg": "#F8FAFC",
            "list_fg": "#0F172A",
            "table_alt": "#F1F5F9",
            "grid": "#E2E8F0",
            "hdr_bg": "#E2E8F0",
            "hdr_fg": "#1E3A8A",
            "tab_bg": "#E2E8F0",
            "tab_fg": "#475569",
            "slider_groove": "#CBD5E1",
            "scroll_bg": "#F1F5F9",
            "scroll_handle": "#94A3B8",
            "brand": "#1D4ED8",
            "info_title": "#1D4ED8",
            "accent_mono": "#1D4ED8",
            "verify_fg": "#047857",
            "code_fg": "#0F172A",
            "code_green_fg": "#047857",
            "code_amber_fg": "#B45309",
            "speed_fg": "#0284C7",
        }
    else:
        c = {
            "win_bg": "#0B1120",
            "sidebar_bg": "#0F172A",
            "sidebar_bd": "#1E293B",
            "card_bg": "#111C33",
            "card_bd": "#26354F",
            "subcard_bg": "#0F172A",
            "text": "#F8FAFC",
            "label": "#E2E8F0",
            "muted": "#94A3B8",
            "nav_fg": "#94A3B8",
            "nav_hover_bg": "#1E293B",
            "nav_hover_fg": "#F8FAFC",
            "btn_bg": "#1E293B",
            "btn_fg": "#F8FAFC",
            "btn_bd": "#334155",
            "btn_hover": "#283548",
            "btn_hover_bd": "#475569",
            "btn_press": "#0F172A",
            "input_bg": "#0F172A",
            "input_fg": "#F8FAFC",
            "input_bd": "#334155",
            "list_bg": "#0B1221",
            "list_fg": "#E2E8F0",
            "table_alt": "#101A2F",
            "grid": "#24324B",
            "hdr_bg": "#17233B",
            "hdr_fg": "#93C5FD",
            "tab_bg": "#0F172A",
            "tab_fg": "#94A3B8",
            "slider_groove": "#1E293B",
            "scroll_bg": "#0B1120",
            "scroll_handle": "#334155",
            "brand": "#38BDF8",
            "info_title": "#93C5FD",
            "accent_mono": "#93C5FD",
            "verify_fg": "#34D399",
            "code_fg": "#E2E8F0",
            "code_green_fg": "#A7F3D0",
            "code_amber_fg": "#FDE68A",
            "speed_fg": "#38BDF8",
        }

    return f"""
QMainWindow, QWidget#MainRoot {{
    background-color: {c["win_bg"]};
    color: {c["text"]};
    font-family: "Tahoma", "Segoe UI", sans-serif;
    font-size: 10pt;
}}
QFrame#Sidebar {{
    background-color: {c["sidebar_bg"]};
    border-right: 1px solid {c["sidebar_bd"]};
}}
QFrame#Card {{
    background-color: {c["card_bg"]};
    border: 1px solid {c["card_bd"]};
    border-radius: 12px;
}}
QFrame#SubCard {{
    background-color: {c["subcard_bg"]};
    border: 1px solid {c["card_bd"]};
    border-radius: 10px;
}}
QLabel {{
    color: {c["label"]};
    background: transparent;
}}
QLabel#TitleLabel {{
    color: {c["text"]};
    font-size: 16pt;
    font-weight: bold;
}}
QLabel#SubtitleLabel {{
    color: {c["muted"]};
    font-size: 9.5pt;
}}
QLabel#CardTitle {{
    color: {c["text"]};
    font-size: 10.5pt;
    font-weight: bold;
}}
QLabel#MutedLabel {{
    color: {c["muted"]};
    font-size: 9pt;
}}
QLabel#BrandTitle {{
    color: {c["brand"]};
    font-size: 16pt;
    font-weight: bold;
}}
QLabel#InfoTitle {{
    color: {c["info_title"]};
    font-weight: bold;
    font-size: 9.5pt;
}}
QLabel#MonoAccent {{
    font-family: "Consolas", monospace;
    color: {c["accent_mono"]};
    font-size: 9.5pt;
}}
QLabel#VerifyBanner {{
    color: {c["verify_fg"]};
    font-weight: bold;
    font-size: 9.5pt;
}}
QLabel#SpeedVal {{
    color: {c["speed_fg"]};
    font-family: "Consolas", monospace;
    font-size: 9pt;
    font-weight: bold;
}}
QLabel#CodeBox {{
    background-color: {c["list_bg"]};
    border: 1px solid {c["card_bd"]};
    border-radius: 8px;
    padding: 8px 10px;
    font-family: "Consolas", monospace;
    color: {c["code_fg"]};
    font-size: 9.5pt;
}}
QLabel#CodeBoxGreen {{
    background-color: {c["list_bg"]};
    border: 1px solid {c["card_bd"]};
    border-radius: 8px;
    padding: 8px;
    font-family: "Consolas", monospace;
    color: {c["code_green_fg"]};
    font-size: 9pt;
}}
QLabel#CodeBoxAmber {{
    background-color: {c["list_bg"]};
    border: 1px solid {c["card_bd"]};
    border-radius: 8px;
    padding: 8px;
    font-family: "Consolas", monospace;
    color: {c["code_amber_fg"]};
    font-size: 9pt;
}}
QPushButton#NavBtn {{
    background-color: transparent;
    color: {c["nav_fg"]};
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 11px 14px;
    text-align: left;
    font-size: 10pt;
    font-weight: bold;
}}
QPushButton#NavBtn:hover {{
    background-color: {c["nav_hover_bg"]};
    color: {c["nav_hover_fg"]};
}}
QPushButton#NavBtn:checked {{
    background-color: #1D4ED8;
    color: #FFFFFF;
    border: 1px solid #3B82F6;
}}
QPushButton {{
    background-color: {c["btn_bg"]};
    color: {c["btn_fg"]};
    border: 1px solid {c["btn_bd"]};
    border-radius: 8px;
    padding: 7px 14px;
    font-weight: bold;
    font-size: 9.5pt;
}}
QPushButton:hover {{
    background-color: {c["btn_hover"]};
    border-color: {c["btn_hover_bd"]};
}}
QPushButton:pressed {{
    background-color: {c["btn_press"]};
}}
QPushButton:checked {{
    background-color: #2563EB;
    border-color: #60A5FA;
    color: #FFFFFF;
}}
QPushButton#PrimaryBtn {{
    background-color: #2563EB;
    border: 1px solid #3B82F6;
    color: #FFFFFF;
}}
QPushButton#PrimaryBtn:hover {{
    background-color: #1D4ED8;
}}
QPushButton#SuccessBtn {{
    background-color: #059669;
    border: 1px solid #10B981;
    color: #FFFFFF;
}}
QPushButton#SuccessBtn:hover {{
    background-color: #047857;
}}
QPushButton#DangerBtn {{
    background-color: #B91C1C;
    border: 1px solid #EF4444;
    color: #FFFFFF;
}}
QPushButton#DangerBtn:hover {{
    background-color: #991B1B;
}}
QLineEdit, QSpinBox, QComboBox {{
    background-color: {c["input_bg"]};
    color: {c["input_fg"]};
    border: 1px solid {c["input_bd"]};
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 9.5pt;
}}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{
    border-color: #38BDF8;
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: {c["input_bg"]};
    color: {c["input_fg"]};
    selection-background-color: #2563EB;
    selection-color: #FFFFFF;
    border: 1px solid {c["input_bd"]};
}}
QTextEdit, QListWidget {{
    background-color: {c["list_bg"]};
    color: {c["list_fg"]};
    border: 1px solid {c["card_bd"]};
    border-radius: 8px;
    padding: 6px;
    font-family: "Consolas", monospace;
    font-size: 9.5pt;
}}
QListWidget::item {{
    padding: 5px 8px;
    border-radius: 5px;
}}
QListWidget::item:selected {{
    background-color: #1D4ED8;
    color: #FFFFFF;
}}
QTableWidget {{
    background-color: {c["list_bg"]};
    alternate-background-color: {c["table_alt"]};
    color: {c["list_fg"]};
    gridline-color: {c["grid"]};
    border: 1px solid {c["card_bd"]};
    border-radius: 8px;
    font-size: 9pt;
}}
QHeaderView::section {{
    background-color: {c["hdr_bg"]};
    color: {c["hdr_fg"]};
    padding: 6px;
    border: none;
    border-bottom: 1px solid {c["btn_bd"]};
    font-weight: bold;
}}
QTabWidget::pane {{
    border: 1px solid {c["card_bd"]};
    border-radius: 10px;
    background-color: {c["card_bg"]};
    top: -1px;
}}
QTabBar::tab {{
    background-color: {c["tab_bg"]};
    color: {c["tab_fg"]};
    border: 1px solid {c["card_bd"]};
    padding: 7px 14px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 4px;
    font-weight: bold;
}}
QTabBar::tab:selected {{
    background-color: #1D4ED8;
    color: #FFFFFF;
    border-color: #3B82F6;
}}
QSlider::groove:horizontal {{
    height: 6px;
    background: {c["slider_groove"]};
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: #2563EB;
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}}
QScrollBar:vertical {{
    background: {c["scroll_bg"]};
    width: 10px;
    border-radius: 5px;
}}
QScrollBar::handle:vertical {{
    background: {c["scroll_handle"]};
    border-radius: 5px;
    min-height: 24px;
}}
"""


APP_STYLESHEET = get_stylesheet("dark")


def _make_card(object_name: str = "Card") -> QFrame:
    frame = QFrame()
    frame.setObjectName(object_name)
    return frame


_LIGHT_KPI_MAP = {
    "#38BDF8": "#0284C7",
    "#10B981": "#059669",
    "#F59E0B": "#D97706",
    "#EF4444": "#DC2626",
    "#94A3B8": "#475569",
}


def _make_kpi_card(title: str, value: str, accent: str = "#38BDF8") -> tuple[QFrame, QLabel]:
    card = _make_card("SubCard")
    lay = QVBoxLayout(card)
    lay.setContentsMargins(12, 10, 12, 10)
    lay.setSpacing(3)
    lbl_title = QLabel(title)
    lbl_title.setObjectName("MutedLabel")
    lbl_val = QLabel(value)
    lbl_val.setProperty("dark_accent", accent)
    lbl_val.setProperty("light_accent", _LIGHT_KPI_MAP.get(accent, accent))
    active_col = accent if CURRENT_THEME == "dark" else _LIGHT_KPI_MAP.get(accent, accent)
    lbl_val.setStyleSheet(f"color: {active_col}; font-size: 13pt; font-weight: bold;")
    lay.addWidget(lbl_title)
    lay.addWidget(lbl_val)
    return card, lbl_val


def _make_speed_control(
    timer: QTimer,
    default_ms: int = 650,
    min_ms: int = 100,
    max_ms: int = 1600,
) -> tuple[QWidget, QSlider, QLabel, Any]:
    """Create a Slow -> Fast slider with live ms readout bound to *timer*."""
    box = QWidget()
    lay = QHBoxLayout(box)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(6)

    lbl_prefix = QLabel("Speed:")
    lbl_slow = QLabel("Slow")
    lbl_slow.setObjectName("MutedLabel")
    lbl_fast = QLabel("Fast")
    lbl_fast.setObjectName("MutedLabel")

    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setRange(min_ms, max_ms)
    slider.setValue(max_ms + min_ms - default_ms)
    slider.setFixedWidth(115)

    lbl_val = QLabel(f"{default_ms} ms")
    lbl_val.setFixedWidth(56)
    lbl_val.setObjectName("SpeedVal")

    def _get_interval() -> int:
        return max_ms + min_ms - slider.value()

    def _on_changed(_v: int) -> None:
        ms = _get_interval()
        lbl_val.setText(f"{ms} ms")
        if timer.isActive():
            timer.setInterval(ms)

    slider.valueChanged.connect(_on_changed)

    lay.addWidget(lbl_prefix)
    lay.addWidget(lbl_slow)
    lay.addWidget(slider)
    lay.addWidget(lbl_fast)
    lay.addWidget(lbl_val)
    return box, slider, lbl_val, _get_interval


def _draw_pill(
    painter: QPainter,
    cx: float,
    cy: float,
    text: str,
    bg_color: str,
    fg_color: str,
    border_color: str | None = None,
    font_size: float = 9,
    pad_x: float = 7,
    pad_y: float = 2.5,
) -> None:
    font = QFont(FONT_UI)
    font.setPointSizeF(float(font_size))
    font.setBold(True)
    painter.setFont(font)
    fm = QFontMetrics(font)
    tw = fm.horizontalAdvance(text)
    th = fm.height()
    rect = QRectF(cx - tw / 2 - pad_x, cy - th / 2 - pad_y, tw + 2 * pad_x, th + 2 * pad_y)
    painter.setBrush(QColor(bg_color))
    if border_color:
        painter.setPen(QPen(QColor(border_color), 1.5))
    else:
        painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(rect, 7, 7)
    painter.setPen(QColor(fg_color))
    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


# =====================================================================
# 1. STACK ADT PLAYGROUND
# =====================================================================


class StackCanvas(QWidget):
    """Custom QPainter visualization of a LIFO Stack container."""

    def __init__(self) -> None:
        super().__init__()
        self.items: list[str] = []
        self.highlight_top: bool = False
        self.status_banner: str = "Stack initialized (empty)"
        self.setMinimumSize(380, 420)

    def update_state(self, items: list[str], banner: str, highlight_top: bool = False) -> None:
        self.items = list(items)
        self.status_banner = banner
        self.highlight_top = highlight_top
        self.update()

    def paintEvent(self, event: Any) -> None:  # noqa: N802
        t = get_theme()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        p.fillRect(self.rect(), QColor(t["canvas_bg"]))

        # Status pill at top
        _draw_pill(
            p,
            w / 2,
            26,
            self.status_banner,
            bg_color=t["banner_bg"],
            fg_color=t["banner_fg"],
            border_color=t["banner_bd"],
            font_size=9,
            pad_x=12,
            pad_y=4,
        )

        # Stack bucket geometry
        box_w = min(260.0, w * 0.48)
        box_x = (w - box_w) / 2 + 24
        top_y = 66.0
        bottom_y = h - 42.0
        box_h = bottom_y - top_y

        # U-shaped stack bucket
        pen_bucket = QPen(QColor(t["muted_stroke"]), 3.0)
        p.setPen(pen_bucket)
        p.drawLine(QPointF(box_x, top_y), QPointF(box_x, bottom_y))
        p.drawLine(QPointF(box_x, bottom_y), QPointF(box_x + box_w, bottom_y))
        p.drawLine(QPointF(box_x + box_w, bottom_y), QPointF(box_x + box_w, top_y))

        p.setPen(QColor(t["muted_text"]))
        p.setFont(QFont(FONT_UI, 9, QFont.Weight.Bold))
        p.drawText(QRectF(box_x, bottom_y + 8, box_w, 24), Qt.AlignmentFlag.AlignCenter, "LIFO Stack Bottom (Index 0)")

        if not self.items:
            p.setPen(QColor(t["empty_text"]))
            p.setFont(QFont(FONT_UI, 11, QFont.Weight.Bold))
            p.drawText(QRectF(box_x, top_y, box_w, box_h), Qt.AlignmentFlag.AlignCenter, "EMPTY STACK\nPush items to begin")
            p.end()
            return

        max_visible = max(len(self.items), 7)
        slot_h = min(46.0, (box_h - 18.0) / max_visible)
        palette = ["#2563EB", "#0284C7", "#0D9488", "#059669", "#7C3AED", "#D97706"]

        for idx, val in enumerate(self.items):
            y = bottom_y - 8 - (idx + 1) * slot_h
            rect = QRectF(box_x + 12, y + 3, box_w - 24, slot_h - 6)
            is_top = idx == len(self.items) - 1
            color_hex = "#F59E0B" if (is_top and self.highlight_top) else palette[idx % len(palette)]

            grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
            grad.setColorAt(0.0, QColor(color_hex))
            grad.setColorAt(1.0, QColor(color_hex).darker(125))
            p.setBrush(grad)
            p.setPen(QPen(QColor("#F59E0B" if is_top else t["stack_border"]), 2.2 if is_top else 1.2))
            p.drawRoundedRect(rect, 8, 8)

            p.setPen(QColor("#FFFFFF"))
            p.setFont(QFont(FONT_UI, 10, QFont.Weight.Bold))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(val))

            # Index badge to the right
            p.setPen(QColor(t["muted_text"]))
            p.setFont(QFont(FONT_MONO, 9))
            p.drawText(
                QRectF(box_x + box_w + 10, rect.y(), 55, rect.height()),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                f"[{idx}]",
            )

            if is_top:
                arrow_x = box_x - 10
                mid_y = rect.center().y()
                _draw_pill(
                    p,
                    arrow_x - 42,
                    mid_y,
                    "TOP ->",
                    bg_color=t["top_pill_bg"],
                    fg_color=t["top_pill_fg"],
                    border_color=t["top_pill_bd"],
                    font_size=9,
                    pad_x=8,
                    pad_y=3,
                )
        p.end()


class StackPage(QWidget):
    """Interactive Stack ADT playground page."""

    def __init__(self) -> None:
        super().__init__()
        self.stack: Stack[str] = Stack(name="InteractiveStack")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_demo_tick)
        self._demo_script: list[tuple[str, str]] = []
        self._demo_pos = 0
        self._build_ui()
        self.load_demo()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(14)

        # Header
        hdr = QVBoxLayout()
        t = QLabel("Stack ADT Playground (LIFO)")
        t.setObjectName("TitleLabel")
        s = QLabel("Experiment with O(1) push, pop, peek, and StackUnderflowError protection powered by stack_adt.py.")
        s.setObjectName("SubtitleLabel")
        hdr.addWidget(t)
        hdr.addWidget(s)
        root.addLayout(hdr)

        # Controls card (Row 1: Stack ops | Row 2: Animated demo + speed)
        ctrl_card = _make_card()
        ctrl_outer = QVBoxLayout(ctrl_card)
        ctrl_outer.setContentsMargins(14, 10, 14, 10)
        ctrl_outer.setSpacing(8)

        ctrl_lay = QHBoxLayout()
        ctrl_lay.setSpacing(10)

        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("Enter value to push (e.g., Disk 4, Node 12, 'Data')...")
        self.input_edit.returnPressed.connect(self.on_push)

        self.btn_push = QPushButton("Push")
        self.btn_push.setObjectName("PrimaryBtn")
        self.btn_push.clicked.connect(self.on_push)

        self.btn_pop = QPushButton("Pop")
        self.btn_pop.setObjectName("DangerBtn")
        self.btn_pop.clicked.connect(self.on_pop)

        self.btn_peek = QPushButton("Peek")
        self.btn_peek.setObjectName("SuccessBtn")
        self.btn_peek.clicked.connect(self.on_peek)

        self.btn_demo = QPushButton("Load Demo")
        self.btn_demo.clicked.connect(self.load_demo)

        self.btn_clear = QPushButton("Clear")
        self.btn_clear.clicked.connect(self.on_clear)

        ctrl_lay.addWidget(self.input_edit, 1)
        ctrl_lay.addWidget(self.btn_push)
        ctrl_lay.addWidget(self.btn_pop)
        ctrl_lay.addWidget(self.btn_peek)
        ctrl_lay.addWidget(self.btn_demo)
        ctrl_lay.addWidget(self.btn_clear)
        ctrl_outer.addLayout(ctrl_lay)

        row2 = QHBoxLayout()
        row2.setSpacing(10)
        self.btn_play = QPushButton("Play LIFO Demo")
        self.btn_play.setObjectName("PrimaryBtn")
        self.btn_play.clicked.connect(self.toggle_play)
        speed_box, self.speed_slider, self.lbl_speed, self._get_interval = _make_speed_control(
            self.timer, default_ms=700
        )
        row2.addWidget(self.btn_play)
        row2.addWidget(speed_box)
        row2.addStretch()
        ctrl_outer.addLayout(row2)
        root.addWidget(ctrl_card)

        # Main split
        split = QSplitter(Qt.Orientation.Horizontal)
        canvas_card = _make_card()
        c_lay = QVBoxLayout(canvas_card)
        c_lay.setContentsMargins(12, 12, 12, 12)
        self.canvas = StackCanvas()
        c_lay.addWidget(self.canvas)

        right_card = _make_card()
        r_lay = QVBoxLayout(right_card)
        r_lay.setContentsMargins(14, 14, 14, 14)
        r_lay.setSpacing(12)

        kpi_row = QHBoxLayout()
        c1, self.lbl_size = _make_kpi_card("Stack Size", "0", "#38BDF8")
        c2, self.lbl_top = _make_kpi_card("Top Element (peek)", "None", "#10B981")
        c3, self.lbl_empty = _make_kpi_card("is_empty()", "True", "#F59E0B")
        kpi_row.addWidget(c1)
        kpi_row.addWidget(c2)
        kpi_row.addWidget(c3)
        r_lay.addLayout(kpi_row)

        lbl_log = QLabel("Live Operation Log & Complexity (Push/Pop/Peek = O(1))")
        lbl_log.setObjectName("CardTitle")
        r_lay.addWidget(lbl_log)

        self.log_list = QListWidget()
        self.log_list.setWordWrap(True)
        self.log_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        r_lay.addWidget(self.log_list, 1)

        split.addWidget(canvas_card)
        split.addWidget(right_card)
        split.setStretchFactor(0, 5)
        split.setStretchFactor(1, 4)
        root.addWidget(split, 1)

    def _refresh(self, banner: str, highlight_top: bool = False) -> None:
        items = [str(x) for x in self.stack.to_list()]
        self.canvas.update_state(items, banner, highlight_top=highlight_top)
        self.lbl_size.setText(str(self.stack.size()))
        self.lbl_empty.setText(str(self.stack.is_empty()))
        self.lbl_top.setText("Empty" if self.stack.is_empty() else str(self.stack.peek()))

    def _append_log(self, msg: str) -> None:
        self.log_list.insertItem(0, msg)

    def on_push(self) -> None:
        val = self.input_edit.text().strip()
        if not val:
            val = f"Item {self.stack.size() + 1}"
        self.stack.push(val)
        self.input_edit.clear()
        self._append_log(f"push({val!r}) -> size={self.stack.size()}")
        self._refresh(f"Pushed {val!r} onto top of stack", highlight_top=True)

    def on_pop(self) -> None:
        try:
            popped = self.stack.pop()
            self._append_log(f"pop() -> {popped!r} (remaining={self.stack.size()})")
            self._refresh(f"Popped {popped!r} from top of stack")
        except StackUnderflowError as err:
            self._append_log(f"StackUnderflowError: {err}")
            self._refresh(f"Blocked: {err}")

    def on_peek(self) -> None:
        try:
            top = self.stack.peek()
            self._append_log(f"peek() -> {top!r} (stack unchanged)")
            self._refresh(f"Peeked top item: {top!r}", highlight_top=True)
        except StackUnderflowError as err:
            self._append_log(f"StackUnderflowError: {err}")
            self._refresh(f"Blocked: {err}")

    def on_clear(self) -> None:
        self._stop_timer()
        self.stack = Stack(name="InteractiveStack")
        self._append_log("Cleared stack -> []")
        self._refresh("Stack cleared (empty)")

    def load_demo(self) -> None:
        self._stop_timer()
        self.stack = Stack(name="InteractiveStack", items=["Base Frame", "Node A", "Disk 2", "Disk 1"])
        self.log_list.clear()
        self._append_log("Loaded demo stack: ['Base Frame', 'Node A', 'Disk 2', 'Disk 1']")
        self._refresh("Loaded demo stack (4 items)")

    def toggle_play(self) -> None:
        if self.timer.isActive():
            self._stop_timer()
        else:
            self.stack = Stack(name="InteractiveStack")
            self.log_list.clear()
            self._append_log("Starting animated LIFO demo...")
            self._refresh("Starting animated LIFO demo...")
            self._demo_script = [
                ("push", "Base Frame"),
                ("push", "Node A"),
                ("push", "Disk 2"),
                ("push", "Disk 1"),
                ("peek", ""),
                ("pop", ""),
                ("pop", ""),
            ]
            self._demo_pos = 0
            self.timer.start(self._get_interval())
            self.btn_play.setText("Pause Demo")

    def _stop_timer(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
        self.btn_play.setText("Play LIFO Demo")

    def _on_demo_tick(self) -> None:
        if self._demo_pos >= len(self._demo_script):
            self._stop_timer()
            return
        op, arg = self._demo_script[self._demo_pos]
        self._demo_pos += 1
        if op == "push":
            self.input_edit.setText(arg)
            self.on_push()
        elif op == "peek":
            self.on_peek()
        elif op == "pop":
            self.on_pop()


# =====================================================================
# 2. PROBLEM 1: TOWER OF HANOI
# =====================================================================


class HanoiCanvas(QWidget):
    """Animated QPainter canvas drawing 3 pegs and proportional disks."""

    DISK_PALETTE = [
        "#38BDF8",
        "#F59E0B",
        "#818CF8",
        "#10B981",
        "#F472B6",
        "#FB7185",
        "#A78BFA",
    ]

    def __init__(self) -> None:
        super().__init__()
        self.n: int = 3
        self.peg_states: dict[str, list[int]] = {"A": [3, 2, 1], "B": [], "C": []}
        self.last_move: HanoiMove | None = None
        self.setMinimumSize(520, 400)

    def set_state(self, n: int, peg_states: dict[str, list[int]], last_move: HanoiMove | None) -> None:
        self.n = n
        self.peg_states = {k: list(v) for k, v in peg_states.items()}
        self.last_move = last_move
        self.update()

    def paintEvent(self, event: Any) -> None:  # noqa: N802
        t = get_theme()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(t["canvas_bg"]))

        if self.last_move is None:
            banner = f"Initial State: All {self.n} disks stacked on Peg A"
            b_bg, b_fg, b_bd = t["banner_idle_bg"], t["banner_idle_fg"], t["banner_idle_bd"]
        else:
            mv = self.last_move
            banner = f"Step {mv.step}: Move Disk {mv.disk} from Peg {mv.source} -> Peg {mv.destination}"
            b_bg, b_fg, b_bd = t["banner_ok_bg"], t["banner_ok_fg"], t["banner_ok_bd"]

        _draw_pill(p, w / 2, 28, banner, b_bg, b_fg, b_bd, font_size=10, pad_x=14, pad_y=4)

        base_y = h - 58.0
        peg_top = 86.0
        peg_xs = [w * 0.20, w * 0.50, w * 0.80]

        # Platform
        p.setBrush(QColor(t["platform"]))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(36, base_y, w - 72, 12), 5, 5)

        max_disk_w = min(w * 0.24, 190.0)
        min_disk_w = max(46.0, max_disk_w * 0.34)
        disk_h = min(32.0, (base_y - peg_top - 24.0) / max(self.n, 3))

        for name, px in zip(("A", "B", "C"), peg_xs):
            # Rod
            p.setBrush(QColor(t["rod"]))
            p.drawRoundedRect(QRectF(px - 5, peg_top, 10, base_y - peg_top), 4, 4)

            p.setPen(QColor(t["peg_label"]))
            p.setFont(QFont(FONT_UI, 11, QFont.Weight.Bold))
            p.drawText(QRectF(px - 45, base_y + 18, 90, 26), Qt.AlignmentFlag.AlignCenter, f"Peg {name}")

            stack_disks = self.peg_states[name]
            for lvl, disk_id in enumerate(stack_disks):
                ratio = (disk_id - 1) / max(1, self.n - 1) if self.n > 1 else 0.4
                dw = min_disk_w + ratio * (max_disk_w - min_disk_w)
                dy = base_y - (lvl + 1) * (disk_h + 4)
                rect = QRectF(px - dw / 2, dy, dw, disk_h)

                c_hex = self.DISK_PALETTE[(disk_id - 1) % len(self.DISK_PALETTE)]
                grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
                grad.setColorAt(0.0, QColor(c_hex))
                grad.setColorAt(1.0, QColor(c_hex).darker(125))
                p.setBrush(grad)

                is_moved = self.last_move is not None and self.last_move.disk == disk_id and self.last_move.destination == name
                p.setPen(QPen(QColor("#FEF08A" if is_moved else "#0F172A"), 2.4 if is_moved else 1.5))
                p.drawRoundedRect(rect, 8, 8)

                p.setPen(QColor("#0F172A" if disk_id in (1, 2) else "#FFFFFF"))
                p.setFont(QFont(FONT_UI, 9, QFont.Weight.Bold))
                p.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"Disk {disk_id}")

        p.end()


class HanoiPage(QWidget):
    """Interactive Tower of Hanoi page with animation and step scrubbing."""

    def __init__(self) -> None:
        super().__init__()
        self.n = 3
        self.moves: list[HanoiMove] = []
        self.step_idx = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_tick)
        self._build_ui()
        self._recompute(3)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(14)

        hdr = QVBoxLayout()
        t = QLabel("Problem 1: Tower of Hanoi (Recursion + Stack Pegs)")
        t.setObjectName("TitleLabel")
        s = QLabel("Recursive divide-and-conquer moving n disks from Peg A to Peg C via Peg B in 2^n - 1 valid steps.")
        s.setObjectName("SubtitleLabel")
        hdr.addWidget(t)
        hdr.addWidget(s)
        root.addLayout(hdr)

        # Controls
        ctrl = _make_card()
        cl = QHBoxLayout(ctrl)
        cl.setContentsMargins(14, 10, 14, 10)
        cl.setSpacing(10)

        cl.addWidget(QLabel("Disks (n):"))
        self.spin_n = QSpinBox()
        self.spin_n.setRange(1, 7)
        self.spin_n.setValue(3)
        self.spin_n.valueChanged.connect(self._recompute)
        cl.addWidget(self.spin_n)

        self.btn_prev = QPushButton("Prev")
        self.btn_prev.clicked.connect(self.step_prev)
        self.btn_play = QPushButton("Play")
        self.btn_play.setObjectName("PrimaryBtn")
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_next = QPushButton("Next")
        self.btn_next.clicked.connect(self.step_next)
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.clicked.connect(self.reset_steps)

        cl.addWidget(self.btn_prev)
        cl.addWidget(self.btn_play)
        cl.addWidget(self.btn_next)
        cl.addWidget(self.btn_reset)
        cl.addSpacing(12)
        speed_box, self.speed_slider, self.lbl_speed, self._get_interval = _make_speed_control(
            self.timer, default_ms=650
        )
        cl.addWidget(speed_box)
        cl.addStretch()
        root.addWidget(ctrl)

        split = QSplitter(Qt.Orientation.Horizontal)
        canvas_card = _make_card()
        c_lay = QVBoxLayout(canvas_card)
        c_lay.setContentsMargins(12, 12, 12, 12)
        self.canvas = HanoiCanvas()
        c_lay.addWidget(self.canvas)

        right_card = _make_card()
        r_lay = QVBoxLayout(right_card)
        r_lay.setContentsMargins(14, 14, 14, 14)
        r_lay.setSpacing(10)

        kpi_row = QHBoxLayout()
        k1, self.lbl_step_kpi = _make_kpi_card("Current Step", "0 / 7", "#38BDF8")
        k2, self.lbl_formula = _make_kpi_card("Total Moves (2^n-1)", "7", "#10B981")
        k3, _ = _make_kpi_card("Complexity", "O(2^n) | O(n)", "#F59E0B")
        kpi_row.addWidget(k1)
        kpi_row.addWidget(k2)
        kpi_row.addWidget(k3)
        r_lay.addLayout(kpi_row)

        self.lbl_stacks = QLabel("Stacks -> A: [3, 2, 1] | B: [] | C: []")
        self.lbl_stacks.setObjectName("MonoAccent")
        self.lbl_stacks.setWordWrap(True)
        r_lay.addWidget(self.lbl_stacks)

        lbl_m = QLabel("Move History (click any step to jump):")
        lbl_m.setObjectName("CardTitle")
        r_lay.addWidget(lbl_m)

        self.move_list = QListWidget()
        self.move_list.currentRowChanged.connect(self._on_list_row)
        r_lay.addWidget(self.move_list, 1)

        split.addWidget(canvas_card)
        split.addWidget(right_card)
        split.setStretchFactor(0, 6)
        split.setStretchFactor(1, 4)
        root.addWidget(split, 1)

    def _recompute(self, n: int) -> None:
        self._stop_timer()
        self.n = n
        self.moves, _ = solve_tower_of_hanoi(n)
        self.step_idx = 0
        self.move_list.blockSignals(True)
        self.move_list.clear()
        self.move_list.addItem(f"Step 0: Initial State (A={list(range(n, 0, -1))})")
        for mv in self.moves:
            self.move_list.addItem(f"Step {mv.step}: Disk {mv.disk} ({mv.source} -> {mv.destination})")
        self.move_list.setCurrentRow(0)
        self.move_list.blockSignals(False)
        self._update_view()

    def _update_view(self) -> None:
        if self.step_idx == 0:
            states = {"A": list(range(self.n, 0, -1)), "B": [], "C": []}
            mv = None
        else:
            mv = self.moves[self.step_idx - 1]
            states = mv.peg_states

        self.canvas.set_state(self.n, states, mv)
        total = len(self.moves)
        self.lbl_step_kpi.setText(f"{self.step_idx} / {total}")
        self.lbl_formula.setText(str(total))
        self.lbl_stacks.setText(f"Stacks -> A: {states['A']}  |  B: {states['B']}  |  C: {states['C']}")

        self.move_list.blockSignals(True)
        self.move_list.setCurrentRow(self.step_idx)
        self.move_list.blockSignals(False)

    def _on_list_row(self, row: int) -> None:
        if 0 <= row <= len(self.moves):
            self._stop_timer()
            self.step_idx = row
            self._update_view()

    def step_next(self) -> None:
        if self.step_idx < len(self.moves):
            self.step_idx += 1
            self._update_view()
        else:
            self._stop_timer()

    def step_prev(self) -> None:
        self._stop_timer()
        if self.step_idx > 0:
            self.step_idx -= 1
            self._update_view()

    def reset_steps(self) -> None:
        self._stop_timer()
        self.step_idx = 0
        self._update_view()

    def toggle_play(self) -> None:
        if self.timer.isActive():
            self._stop_timer()
        else:
            if self.step_idx >= len(self.moves):
                self.step_idx = 0
                self._update_view()
            self.timer.start(self._get_interval())
            self.btn_play.setText("Pause")

    def _stop_timer(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
        self.btn_play.setText("Play")

    def _on_tick(self) -> None:
        if self.step_idx < len(self.moves):
            self.step_idx += 1
            self._update_view()
        else:
            self._stop_timer()


# =====================================================================
# 3. PROBLEM 2: BINARY TREE TRAVERSALS
# =====================================================================


class TreeCanvas(QWidget):
    """Interactive 31-node binary tree canvas showing live visit progression."""

    def __init__(self) -> None:
        super().__init__()
        self.order: list[int] = []
        self.visited_count: int = 31
        self.accent: str = "#3B82F6"
        self.setMinimumSize(780, 420)

    def set_state(self, order: list[int], visited_count: int, accent: str) -> None:
        self.order = order
        self.visited_count = visited_count
        self.accent = accent
        self.update()

    def paintEvent(self, event: Any) -> None:  # noqa: N802
        t = get_theme()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(t["canvas_bg"]))

        margin_x = 34.0
        usable_w = max(200.0, w - 2 * margin_x)
        top_y = 44.0
        usable_h = max(200.0, h - 92.0)
        level_step = usable_h / 4.0

        positions: dict[int, QPointF] = {}
        for idx in range(1, 32):
            depth = idx.bit_length() - 1
            pos_in_lvl = idx - (1 << depth)
            count_in_lvl = 1 << depth
            step = usable_w / count_in_lvl
            x = margin_x + step * (pos_in_lvl + 0.5)
            y = top_y + depth * level_step
            positions[idx] = QPointF(x, y)

        visited_slice = self.order[: self.visited_count]
        rank_map = {val: rank + 1 for rank, val in enumerate(visited_slice)}
        active_node = visited_slice[-1] if visited_slice else None

        # Edges
        for i in range(1, 16):
            pt_p = positions[i]
            for child in (2 * i, 2 * i + 1):
                both_vis = i in rank_map and child in rank_map
                pen = QPen(QColor(self.accent if both_vis else t["edge_unvisited"]), 2.2 if both_vis else 1.5)
                p.setPen(pen)
                p.drawLine(pt_p, positions[child])

        # Nodes
        radius = max(13.0, min(20.0, usable_w / 62.0))
        for i in range(1, 32):
            pt = positions[i]
            depth = i.bit_length() - 1
            rect = QRectF(pt.x() - radius, pt.y() - radius, 2 * radius, 2 * radius)
            is_active = i == active_node
            is_visited = i in rank_map

            if is_active:
                p.setBrush(QColor("#F59E0B"))
                p.setPen(QPen(QColor("#D97706"), 2.8))
                fg = "#0F172A"
            elif is_visited:
                p.setBrush(QColor(t["node_visited_bg"]))
                p.setPen(QPen(QColor(self.accent), 2.2))
                fg = t["node_visited_fg"]
            else:
                p.setBrush(QColor(t["node_unvisited_bg"]))
                p.setPen(QPen(QColor(t["node_unvisited_bd"]), 1.6))
                fg = t["node_unvisited_fg"]

            p.drawEllipse(rect)
            p.setPen(QColor(fg))
            p.setFont(QFont(FONT_UI, 9, QFont.Weight.Bold))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(i))

            if is_visited:
                badge_y = pt.y() + radius + 13 if depth == 4 else pt.y() - radius - 13
                _draw_pill(
                    p,
                    pt.x(),
                    badge_y,
                    f"#{rank_map[i]}",
                    bg_color="#F59E0B" if is_active else self.accent,
                    fg_color="#0F172A" if is_active else "#FFFFFF",
                    font_size=7,
                    pad_x=5,
                    pad_y=1.5,
                )

        p.end()


class TreePage(QWidget):
    """Interactive 31-node Binary Tree Traversal visualizer."""

    MODES = {
        "Pre-order": ("Root -> Left -> Right", "#3B82F6"),
        "In-order": ("Left -> Root -> Right", "#8B5CF6"),
        "Post-order": ("Left -> Right -> Root", "#F59E0B"),
        "Level-order": ("Breadth-First (FIFO Queue)", "#10B981"),
    }

    def __init__(self) -> None:
        super().__init__()
        self.root_node = build_assignment_tree(31)
        self.traversals = {
            "Pre-order": preorder_recursive(self.root_node),
            "In-order": inorder_recursive(self.root_node),
            "Post-order": postorder_recursive(self.root_node),
            "Level-order": levelorder_traversal(self.root_node),
        }
        assert self.traversals["Pre-order"] == preorder_iterative(self.root_node)
        assert self.traversals["In-order"] == inorder_iterative(self.root_node)
        assert self.traversals["Post-order"] == postorder_iterative(self.root_node)

        self.current_mode = "Pre-order"
        self.visited_count = 31
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_tick)
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(12)

        hdr = QVBoxLayout()
        t = QLabel("Problem 2: Binary Tree Traversals (31 Nodes)")
        t.setObjectName("TitleLabel")
        s = QLabel("Step through Pre-order, In-order, Post-order (recursive & Stack-verified), and Level-order (Queue).")
        s.setObjectName("SubtitleLabel")
        hdr.addWidget(t)
        hdr.addWidget(s)
        root.addLayout(hdr)

        ctrl = _make_card()
        ctrl_outer = QVBoxLayout(ctrl)
        ctrl_outer.setContentsMargins(14, 10, 14, 10)
        ctrl_outer.setSpacing(8)

        cl = QHBoxLayout()
        cl.setSpacing(8)

        self.mode_group = QButtonGroup(self)
        self.mode_buttons: dict[str, QPushButton] = {}
        for mode_name in self.MODES:
            btn = QPushButton(mode_name)
            btn.setCheckable(True)
            if mode_name == self.current_mode:
                btn.setChecked(True)
            btn.clicked.connect(lambda _chk, m=mode_name: self.set_mode(m))
            self.mode_group.addButton(btn)
            self.mode_buttons[mode_name] = btn
            cl.addWidget(btn)

        cl.addStretch()

        self.btn_prev = QPushButton("Prev")
        self.btn_prev.clicked.connect(self.step_prev)
        self.btn_play = QPushButton("Play")
        self.btn_play.setObjectName("PrimaryBtn")
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_next = QPushButton("Next")
        self.btn_next.clicked.connect(self.step_next)
        self.btn_all = QPushButton("Show All")
        self.btn_all.setObjectName("SuccessBtn")
        self.btn_all.clicked.connect(self.show_all)
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.clicked.connect(self.reset_steps)

        cl.addWidget(self.btn_prev)
        cl.addWidget(self.btn_play)
        cl.addWidget(self.btn_next)
        cl.addWidget(self.btn_all)
        cl.addWidget(self.btn_reset)
        ctrl_outer.addLayout(cl)

        row2 = QHBoxLayout()
        speed_box, self.speed_slider, self.lbl_speed, self._get_interval = _make_speed_control(
            self.timer, default_ms=350
        )
        row2.addWidget(speed_box)
        row2.addStretch()
        ctrl_outer.addLayout(row2)
        root.addWidget(ctrl)

        canvas_card = _make_card()
        c_lay = QVBoxLayout(canvas_card)
        c_lay.setContentsMargins(10, 10, 10, 10)
        self.canvas = TreeCanvas()
        c_lay.addWidget(self.canvas)
        root.addWidget(canvas_card, 1)

        footer = _make_card()
        f_lay = QVBoxLayout(footer)
        f_lay.setContentsMargins(14, 10, 14, 10)
        f_lay.setSpacing(6)

        info_row = QHBoxLayout()
        self.lbl_rule = QLabel("")
        self.lbl_rule.setObjectName("CardTitle")
        self.lbl_verify = QLabel("Verified: Recursive == Iterative Stack (PASS)")
        self.lbl_verify.setObjectName("VerifyBanner")
        info_row.addWidget(self.lbl_rule)
        info_row.addStretch()
        info_row.addWidget(self.lbl_verify)
        f_lay.addLayout(info_row)

        self.seq_box = QLabel("")
        self.seq_box.setWordWrap(True)
        self.seq_box.setObjectName("CodeBox")
        f_lay.addWidget(self.seq_box)
        root.addWidget(footer)

    def set_mode(self, mode_name: str) -> None:
        self._stop_timer()
        self.current_mode = mode_name
        self.mode_buttons[mode_name].setChecked(True)
        self.visited_count = 31
        self._refresh()

    def _refresh(self) -> None:
        rule, accent = self.MODES[self.current_mode]
        order = self.traversals[self.current_mode]
        self.canvas.set_state(order, self.visited_count, accent)
        self.lbl_rule.setText(f"{self.current_mode} ({rule}) — Visited {self.visited_count} / 31")
        if self.current_mode == "Level-order":
            self.lbl_verify.setText("Queue: collections.deque FIFO Breadth-First (PASS)")
        else:
            self.lbl_verify.setText("Verified: Recursive == Iterative Stack (PASS)")
        shown = order[: self.visited_count]
        self.seq_box.setText("Sequence: " + (" -> ".join(str(x) for x in shown) if shown else "(press Play or Next to begin)"))

    def step_next(self) -> None:
        if self.visited_count < 31:
            self.visited_count += 1
            self._refresh()
        else:
            self._stop_timer()

    def step_prev(self) -> None:
        self._stop_timer()
        if self.visited_count > 0:
            self.visited_count -= 1
            self._refresh()

    def show_all(self) -> None:
        self._stop_timer()
        self.visited_count = 31
        self._refresh()

    def reset_steps(self) -> None:
        self._stop_timer()
        self.visited_count = 0
        self._refresh()

    def toggle_play(self) -> None:
        if self.timer.isActive():
            self._stop_timer()
        else:
            if self.visited_count >= 31:
                self.visited_count = 0
                self._refresh()
            self.timer.start(self._get_interval())
            self.btn_play.setText("Pause")

    def _stop_timer(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
        self.btn_play.setText("Play")

    def _on_tick(self) -> None:
        if self.visited_count < 31:
            self.visited_count += 1
            self._refresh()
        else:
            self._stop_timer()


# =====================================================================
# 4. PROBLEM 3: HUFFMAN CODING
# =====================================================================


class HuffmanCanvas(QWidget):
    """Draws the Huffman binary tree with '0'/'1' branches and active merge focus."""

    def __init__(self) -> None:
        super().__init__()
        self.root_node: HuffmanNode | None = None
        self.codes: dict[str, str] = {}
        self.active_label: str = ""
        self.setMinimumSize(460, 420)

    def set_tree(self, root_node: HuffmanNode, codes: dict[str, str], active_label: str = "") -> None:
        self.root_node = root_node
        self.codes = codes
        self.active_label = active_label
        self.update()

    def paintEvent(self, event: Any) -> None:  # noqa: N802
        t = get_theme()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(t["canvas_bg"]))

        if self.root_node is None:
            p.end()
            return

        leaves: list[HuffmanNode] = []
        max_depth = 0

        def _scan(node: HuffmanNode, depth: int) -> None:
            nonlocal max_depth
            max_depth = max(max_depth, depth)
            if node.is_leaf():
                leaves.append(node)
                return
            if node.left:
                _scan(node.left, depth + 1)
            if node.right:
                _scan(node.right, depth + 1)

        _scan(self.root_node, 0)
        margin_x = 58.0
        top_y = 48.0
        usable_h = max(180.0, h - 120.0)
        level_h = usable_h / max(1, max_depth)
        leaf_step = (w - 2 * margin_x) / max(1, len(leaves) - 1)

        node_pos: dict[int, QPointF] = {}

        def _place(node: HuffmanNode, depth: int) -> QPointF:
            y = top_y + depth * level_h
            if node.is_leaf():
                idx = leaves.index(node)
                x = w / 2 if len(leaves) == 1 else margin_x + idx * leaf_step
                pt = QPointF(x, y)
                node_pos[id(node)] = pt
                return pt
            assert node.left and node.right
            lp = _place(node.left, depth + 1)
            rp = _place(node.right, depth + 1)
            pt = QPointF((lp.x() + rp.x()) / 2, y)
            node_pos[id(node)] = pt
            return pt

        _place(self.root_node, 0)

        def _draw_edges(node: HuffmanNode) -> None:
            pt = node_pos[id(node)]
            for child, bit, col in ((node.left, "0", "#0284C7"), (node.right, "1", "#D97706")):
                if child is None:
                    continue
                cpt = node_pos[id(child)]
                is_hi = bool(self.active_label) and node.label == self.active_label
                p.setPen(QPen(QColor("#F59E0B" if is_hi else t["muted_stroke"]), 2.8 if is_hi else 2.0))
                p.drawLine(pt, cpt)
                _draw_pill(p, (pt.x() + cpt.x()) / 2, (pt.y() + cpt.y()) / 2, bit, col, "#FFFFFF", font_size=9, pad_x=6, pad_y=1.5)
                _draw_edges(child)

        _draw_edges(self.root_node)

        def _draw_nodes(node: HuffmanNode) -> None:
            pt = node_pos[id(node)]
            is_hi = bool(self.active_label) and node.label == self.active_label
            if node.is_leaf():
                rect = QRectF(pt.x() - 34, pt.y() - 22, 68, 44)
                p.setBrush(QColor(t["huff_leaf_bg"]))
                p.setPen(QPen(QColor("#F59E0B" if is_hi else "#10B981"), 2.4 if is_hi else 2.0))
                p.drawRoundedRect(rect, 10, 10)
                p.setPen(QColor(t["huff_leaf_fg"]))
                p.setFont(QFont(FONT_UI, 10, QFont.Weight.Bold))
                p.drawText(QRectF(pt.x() - 34, pt.y() - 20, 68, 22), Qt.AlignmentFlag.AlignCenter, f"'{node.symbol}'")
                p.setPen(QColor(t["huff_leaf_sub"]))
                p.setFont(QFont(FONT_UI, 8))
                p.drawText(QRectF(pt.x() - 34, pt.y(), 68, 20), Qt.AlignmentFlag.AlignCenter, f"f={node.freq}")
                code = self.codes.get(node.symbol or "", "")
                _draw_pill(p, pt.x(), pt.y() + 34, code, t["code_pill_bg"], t["code_pill_fg"], "#3B82F6", font_size=8.5)
            else:
                r = 22.0
                rect = QRectF(pt.x() - r, pt.y() - r, 2 * r, 2 * r)
                p.setBrush(QColor(t["huff_hi_bg"] if is_hi else t["huff_int_bg"]))
                p.setPen(QPen(QColor("#F59E0B" if is_hi else "#2563EB"), 2.6 if is_hi else 2.0))
                p.drawEllipse(rect)
                p.setPen(QColor(t["huff_hi_fg"] if is_hi else t["huff_int_fg"]))
                p.setFont(QFont(FONT_UI, 10, QFont.Weight.Bold))
                p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(node.freq))
            if node.left:
                _draw_nodes(node.left)
            if node.right:
                _draw_nodes(node.right)

        _draw_nodes(self.root_node)
        p.end()


class HuffmanPage(QWidget):
    """Interactive Huffman Coding workbench with live encode/decode tester."""

    def __init__(self) -> None:
        super().__init__()
        self.frequencies = dict(ASSIGNMENT_FREQUENCIES)
        self.root_node: HuffmanNode | None = None
        self.steps: list[MergeStep] = []
        self.codes: dict[str, str] = {}
        self.merge_idx = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_tick)
        self._build_ui()
        self._recompute()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(12)

        hdr = QVBoxLayout()
        t = QLabel("Problem 3: Huffman Coding (Optimal Prefix Compression)")
        t.setObjectName("TitleLabel")
        s = QLabel("Greedy min-heap construction for symbols a..e, live merge inspection, bit savings, and round-trip encode/decode.")
        s.setObjectName("SubtitleLabel")
        hdr.addWidget(t)
        hdr.addWidget(s)
        root.addLayout(hdr)

        # Controls card (Row 1: Frequencies | Row 2: Merge Playback + Speed)
        ctrl = _make_card()
        ctrl_outer = QVBoxLayout(ctrl)
        ctrl_outer.setContentsMargins(14, 10, 14, 10)
        ctrl_outer.setSpacing(8)

        cl = QHBoxLayout()
        cl.setSpacing(8)

        self.freq_spins: dict[str, QSpinBox] = {}
        for sym, val in ASSIGNMENT_FREQUENCIES.items():
            cl.addWidget(QLabel(f"{sym}:"))
            sp = QSpinBox()
            sp.setRange(1, 999)
            sp.setValue(val)
            sp.setFixedWidth(64)
            self.freq_spins[sym] = sp
            cl.addWidget(sp)

        self.btn_apply = QPushButton("Apply Frequencies")
        self.btn_apply.setObjectName("PrimaryBtn")
        self.btn_apply.clicked.connect(self._on_apply_freqs)

        self.btn_reset_freq = QPushButton("Reset (2,4,8,16,16)")
        self.btn_reset_freq.clicked.connect(self._on_reset_freqs)

        cl.addWidget(self.btn_apply)
        cl.addWidget(self.btn_reset_freq)
        cl.addStretch()
        ctrl_outer.addLayout(cl)

        row2 = QHBoxLayout()
        row2.setSpacing(8)
        self.btn_prev_m = QPushButton("Prev Merge")
        self.btn_prev_m.clicked.connect(self._prev_merge)
        self.btn_play = QPushButton("Play Merges")
        self.btn_play.setObjectName("PrimaryBtn")
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_next_m = QPushButton("Next Merge")
        self.btn_next_m.clicked.connect(self._next_merge)
        speed_box, self.speed_slider, self.lbl_speed, self._get_interval = _make_speed_control(
            self.timer, default_ms=800
        )
        row2.addWidget(self.btn_prev_m)
        row2.addWidget(self.btn_play)
        row2.addWidget(self.btn_next_m)
        row2.addSpacing(10)
        row2.addWidget(speed_box)
        row2.addStretch()
        ctrl_outer.addLayout(row2)
        root.addWidget(ctrl)

        split = QSplitter(Qt.Orientation.Horizontal)

        # Left: Huffman tree canvas
        canvas_card = _make_card()
        c_lay = QVBoxLayout(canvas_card)
        c_lay.setContentsMargins(12, 12, 12, 12)
        self.canvas = HuffmanCanvas()
        c_lay.addWidget(self.canvas)

        # Right: KPIs + code table + merge log + live tester
        right_card = _make_card()
        r_lay = QVBoxLayout(right_card)
        r_lay.setContentsMargins(14, 14, 14, 14)
        r_lay.setSpacing(10)

        kpi_row = QHBoxLayout()
        k1, self.lbl_enc_bits = _make_kpi_card("Encoded Length", "96 bits", "#10B981")
        k2, self.lbl_fix_bits = _make_kpi_card("Fixed (3-bit)", "138 bits", "#94A3B8")
        k3, self.lbl_savings = _make_kpi_card("Compression Saved", "30.43%", "#38BDF8")
        kpi_row.addWidget(k1)
        kpi_row.addWidget(k2)
        kpi_row.addWidget(k3)
        r_lay.addLayout(kpi_row)

        self.code_table = QTableWidget(0, 5)
        self.code_table.setHorizontalHeaderLabels(["Symbol", "Freq", "Code", "Len", "Bits"])
        self.code_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.code_table.verticalHeader().setVisible(False)
        self.code_table.setFixedHeight(192)
        r_lay.addWidget(self.code_table)

        lbl_steps = QLabel("Priority-Queue Merge Steps (click to highlight subtree):")
        lbl_steps.setObjectName("CardTitle")
        r_lay.addWidget(lbl_steps)

        self.merge_list = QListWidget()
        self.merge_list.setWordWrap(True)
        self.merge_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.merge_list.currentRowChanged.connect(self._on_merge_select)
        self.merge_list.setFixedHeight(118)
        r_lay.addWidget(self.merge_list)

        lbl_test = QLabel("Live Encode / Decode Verification:")
        lbl_test.setObjectName("CardTitle")
        r_lay.addWidget(lbl_test)

        test_row = QHBoxLayout()
        self.test_input = QLineEdit("abcdeee")
        self.btn_encode = QPushButton("Encode && Decode")
        self.btn_encode.setObjectName("SuccessBtn")
        self.btn_encode.clicked.connect(self._run_codec_test)
        test_row.addWidget(self.test_input, 1)
        test_row.addWidget(self.btn_encode)
        r_lay.addLayout(test_row)

        self.codec_out = QLabel("")
        self.codec_out.setWordWrap(True)
        self.codec_out.setObjectName("CodeBoxGreen")
        r_lay.addWidget(self.codec_out)

        split.addWidget(canvas_card)
        split.addWidget(right_card)
        split.setStretchFactor(0, 5)
        split.setStretchFactor(1, 5)
        root.addWidget(split, 1)

    def _on_apply_freqs(self) -> None:
        self.frequencies = {sym: sp.value() for sym, sp in self.freq_spins.items()}
        self._recompute()

    def _on_reset_freqs(self) -> None:
        for sym, val in ASSIGNMENT_FREQUENCIES.items():
            self.freq_spins[sym].setValue(val)
        self.frequencies = dict(ASSIGNMENT_FREQUENCIES)
        self._recompute()

    def _recompute(self) -> None:
        self._stop_timer()
        self.root_node, self.steps = build_huffman_tree(self.frequencies)
        self.codes = generate_codes(self.root_node)
        enc_bits = calculate_encoded_length(self.frequencies, self.codes)
        total_syms = sum(self.frequencies.values())
        fixed_w = max(1, math.ceil(math.log2(len(self.frequencies))))
        fixed_bits = total_syms * fixed_w
        savings = ((fixed_bits - enc_bits) / fixed_bits) * 100 if fixed_bits else 0.0

        self.lbl_enc_bits.setText(f"{enc_bits} bits")
        self.lbl_fix_bits.setText(f"{fixed_bits} bits")
        self.lbl_savings.setText(f"{savings:.2f}%")

        self.code_table.setRowCount(len(self.frequencies))
        for r_idx, sym in enumerate(sorted(self.frequencies)):
            fr = self.frequencies[sym]
            cd = self.codes[sym]
            vals = [sym, str(fr), cd, str(len(cd)), str(fr * len(cd))]
            for c_idx, val in enumerate(vals):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.code_table.setItem(r_idx, c_idx, item)

        self.merge_list.blockSignals(True)
        self.merge_list.clear()
        for st in self.steps:
            self.merge_list.addItem(
                f"Step {st.step}: ({st.left_label}:{st.left_freq}) + ({st.right_label}:{st.right_freq}) -> {st.merged_label}:{st.merged_freq}"
            )
        self.merge_idx = len(self.steps) - 1
        self.merge_list.setCurrentRow(self.merge_idx)
        self.merge_list.blockSignals(False)

        active = self.steps[self.merge_idx].merged_label if self.steps else ""
        self.canvas.set_tree(self.root_node, self.codes, active)
        self._run_codec_test()

    def _on_merge_select(self, row: int) -> None:
        if 0 <= row < len(self.steps) and self.root_node is not None:
            self.merge_idx = row
            self.canvas.set_tree(self.root_node, self.codes, self.steps[row].merged_label)

    def _prev_merge(self) -> None:
        self._stop_timer()
        if self.merge_idx > 0:
            self.merge_idx -= 1
            self.merge_list.setCurrentRow(self.merge_idx)

    def _next_merge(self) -> None:
        self._stop_timer()
        if self.merge_idx < len(self.steps) - 1:
            self.merge_idx += 1
            self.merge_list.setCurrentRow(self.merge_idx)

    def toggle_play(self) -> None:
        if self.timer.isActive():
            self._stop_timer()
        else:
            if not self.steps:
                return
            if self.merge_idx >= len(self.steps) - 1:
                self.merge_idx = 0
                self.merge_list.setCurrentRow(0)
            self.timer.start(self._get_interval())
            self.btn_play.setText("Pause")

    def _stop_timer(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
        self.btn_play.setText("Play Merges")

    def _on_tick(self) -> None:
        if self.merge_idx < len(self.steps) - 1:
            self.merge_idx += 1
            self.merge_list.setCurrentRow(self.merge_idx)
        else:
            self._stop_timer()

    def _run_codec_test(self) -> None:
        if self.root_node is None:
            return
        raw = self.test_input.text().strip().lower()
        valid = "".join(ch for ch in raw if ch in self.codes)
        if not valid:
            self.codec_out.setText("Enter characters from {a, b, c, d, e} to test encoding.")
            return
        bits = encode_text(valid, self.codes)
        decoded = decode_bits(bits, self.root_node)
        self.codec_out.setText(f"Input: {valid!r}\nBits ({len(bits)}): {bits}\nDecoded: {decoded!r} (Match={decoded == valid})")


# =====================================================================
# 5. PROBLEM 4: DIJKSTRA'S & PRIM'S GRAPH ALGORITHMS
# =====================================================================


FIG1_NORM_COORDS = {
    "A": (0.13, 0.14),
    "B": (0.48, 0.14),
    "C": (0.86, 0.14),
    "D": (0.31, 0.38),
    "E": (0.67, 0.38),
    "F": (0.08, 0.62),
    "G": (0.23, 0.62),
    "H": (0.46, 0.62),
    "I": (0.67, 0.62),
    "J": (0.86, 0.62),
    "K": (0.31, 0.87),
    "L": (0.86, 0.87),
}

FIG2_NORM_COORDS = {
    "A": (0.16, 0.15),
    "B": (0.42, 0.15),
    "C": (0.71, 0.15),
    "D": (0.31, 0.39),
    "E": (0.51, 0.39),
    "F": (0.88, 0.39),
    "G": (0.51, 0.63),
    "H": (0.71, 0.63),
    "I": (0.33, 0.87),
    "J": (0.76, 0.87),
}


def _ek(u: str, v: str) -> tuple[str, str]:
    return (u, v) if u <= v else (v, u)


class GraphCanvas(QWidget):
    """Interactive QPainter canvas for Figure 1 and Figure 2 (Dijkstra & Prim)."""

    node_clicked = pyqtSignal(str, str)

    def __init__(self) -> None:
        super().__init__()
        self.vertices: list[str] = []
        self.edges: list[tuple[str, str, int]] = []
        self.norm_coords: dict[str, tuple[float, float]] = {}
        self.mode: str = "Dijkstra"
        self.start_vertex: str = "A"
        self.target: str = "L"
        self.distances: dict[str, float] = {}
        self.predecessors: dict[str, str | None] = {}
        self.visited: set[str] = set()
        self.active_vertex: str | None = None
        self.relaxed_edges: set[tuple[str, str]] = set()
        self.mst_edges: list[tuple[str, str, int]] = []
        self.active_mst_edge: tuple[str, str] | None = None
        self.is_fig2: bool = False
        self.status_banner: str = ""
        self._last_pts: dict[str, QPointF] = {}
        self.setMinimumSize(560, 440)
        self.setToolTip("Left-click any vertex to set End | Right-click any vertex to set Start")

    def update_graph(self, **kwargs: Any) -> None:
        for k, v in kwargs.items():
            setattr(self, k, v)
        self.update()

    def mousePressEvent(self, event: Any) -> None:  # noqa: N802
        pos = event.position()
        for v, pt in self._last_pts.items():
            dx = pos.x() - pt.x()
            dy = pos.y() - pt.y()
            if (dx * dx + dy * dy) <= 25.0 * 25.0:
                if event.button() == Qt.MouseButton.RightButton:
                    self.node_clicked.emit(v, "start")
                elif event.button() == Qt.MouseButton.LeftButton:
                    self.node_clicked.emit(v, "end")
                return
        super().mousePressEvent(event)

    def paintEvent(self, event: Any) -> None:  # noqa: N802
        t = get_theme()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(t["canvas_bg"]))

        if self.status_banner:
            _draw_pill(
                p,
                w / 2,
                22,
                self.status_banner,
                bg_color=t["banner_bg"],
                fg_color=t["banner_fg"],
                border_color=t["banner_bd"],
                font_size=8.5,
                pad_x=11,
                pad_y=3,
            )

        pad_x, top_y, bot_y = 48.0, 68.0, 34.0
        usable_w = max(200.0, w - 2 * pad_x)
        usable_h = max(200.0, h - top_y - bot_y)
        pts = {v: QPointF(pad_x + nx * usable_w, top_y + ny * usable_h) for v, (nx, ny) in self.norm_coords.items()}
        self._last_pts = pts

        spt_edges = {_ek(pred, v) for v, pred in self.predecessors.items() if pred is not None}
        target_discovered = (
            self.mode == "Dijkstra"
            and (self.target == self.start_vertex or self.predecessors.get(self.target) is not None)
        )
        path_list = reconstruct_path(self.predecessors, self.start_vertex, self.target) if target_discovered else []
        target_edges = {_ek(path_list[i], path_list[i + 1]) for i in range(len(path_list) - 1)}
        target_nodes = set(path_list)
        mst_set = {_ek(u, v) for u, v, _ in self.mst_edges}

        # Curved A-I edge for Figure 2
        ai_ctrl = QPointF(pad_x + 0.05 * usable_w, top_y + 0.56 * usable_h)

        # Draw edges
        for u, v, wt in self.edges:
            k = _ek(u, v)
            p1, p2 = pts[u], pts[v]

            if self.mode == "Dijkstra":
                if k in target_edges:
                    pen = QPen(QColor("#EF4444"), 4.6)
                    pill_bg, pill_fg, pill_bd = t["target_pill_bg"], t["target_pill_fg"], "#EF4444"
                elif k in self.relaxed_edges:
                    pen = QPen(QColor("#F59E0B"), 3.8)
                    pill_bg, pill_fg, pill_bd = t["relax_pill_bg"], t["relax_pill_fg"], "#F59E0B"
                elif k in spt_edges:
                    pen = QPen(QColor("#3B82F6"), 3.4)
                    pill_bg, pill_fg, pill_bd = t["spt_pill_bg"], t["spt_pill_fg"], "#3B82F6"
                else:
                    pen = QPen(QColor(t["edge_unvisited"]), 1.8)
                    pill_bg, pill_fg, pill_bd = t["edge_pill_bg"], t["edge_pill_fg"], t["edge_pill_bd"]
            else:
                if self.active_mst_edge and k == _ek(*self.active_mst_edge):
                    pen = QPen(QColor("#F59E0B"), 4.6)
                    pill_bg, pill_fg, pill_bd = t["relax_pill_bg"], t["relax_pill_fg"], "#F59E0B"
                elif k in mst_set:
                    pen = QPen(QColor("#10B981"), 4.0)
                    pill_bg, pill_fg, pill_bd = t["mst_pill_bg"], t["mst_pill_fg"], "#10B981"
                else:
                    pen = QPen(QColor(t["edge_unvisited"]), 1.8)
                    pill_bg, pill_fg, pill_bd = t["edge_pill_bg"], t["edge_pill_fg"], t["edge_pill_bd"]

            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            if self.is_fig2 and k == ("A", "I"):
                path = QPainterPath(p1)
                path.quadTo(ai_ctrl, p2)
                p.drawPath(path)
                lx = 0.25 * p1.x() + 0.5 * ai_ctrl.x() + 0.25 * p2.x()
                ly = 0.25 * p1.y() + 0.5 * ai_ctrl.y() + 0.25 * p2.y()
            else:
                p.drawLine(p1, p2)
                lx = (p1.x() + p2.x()) / 2
                ly = (p1.y() + p2.y()) / 2

            _draw_pill(p, lx, ly, str(wt), pill_bg, pill_fg, pill_bd, font_size=8.5, pad_x=5, pad_y=1.5)

        # Draw vertices
        r = 21.0
        for v in self.vertices:
            pt = pts[v]
            rect = QRectF(pt.x() - r, pt.y() - r, 2 * r, 2 * r)
            if v == self.active_vertex:
                fill, bd, fg = "#F59E0B", "#FEF08A", "#0F172A"
            elif v == self.start_vertex:
                fill, bd, fg = "#0284C7", "#7DD3FC", "#FFFFFF"
            elif self.mode == "Dijkstra" and v == self.target:
                fill, bd, fg = "#B91C1C", "#FCA5A5", "#FFFFFF"
            elif self.mode == "Dijkstra" and v in target_nodes:
                fill, bd, fg = "#7F1D1D", "#F87171", "#FFFFFF"
            elif v in self.visited:
                fill, bd, fg = (
                    (t["node_visited_bg"], "#3B82F6", t["node_visited_fg"])
                    if self.mode == "Dijkstra"
                    else (t["mst_pill_bg"], "#10B981", t["mst_pill_fg"])
                )
            else:
                fill, bd, fg = t["node_unvisited_bg"], t["node_unvisited_bd"], t["node_unvisited_fg"]

            p.setBrush(QColor(fill))
            p.setPen(QPen(QColor(bd), 2.4))
            p.drawEllipse(rect)
            p.setPen(QColor(fg))
            p.setFont(QFont(FONT_UI, 11, QFont.Weight.Bold))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, v)

            if self.mode == "Dijkstra":
                d_val = self.distances.get(v, math.inf)
                d_txt = "d=inf" if math.isinf(d_val) else f"d={int(d_val)}"
                _draw_pill(
                    p,
                    pt.x(),
                    pt.y() - r - 14,
                    d_txt,
                    bg_color=t["dist_bg"] if not math.isinf(d_val) else t["dist_inf_bg"],
                    fg_color=t["dist_fg"] if not math.isinf(d_val) else t["dist_inf_fg"],
                    border_color=t["dist_bd"] if not math.isinf(d_val) else t["edge_pill_bd"],
                    font_size=7.5,
                    pad_x=5,
                    pad_y=1.5,
                )

        p.end()


class GraphPage(QWidget):
    """Interactive Dijkstra & Prim visualizer for Figure 1 and Figure 2."""

    def __init__(self) -> None:
        super().__init__()
        self.figure_name = "Figure 1"
        self.algo_mode = "Dijkstra"
        self.start_vertex = "A"
        self.step_idx = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_tick)

        self.vertices: list[str] = []
        self.edges: list[tuple[str, str, int]] = []
        self.adj: dict[str, list[tuple[str, int]]] = {}
        self.matrix: list[list[float]] = []
        self.d_distances: dict[str, float] = {}
        self.d_preds: dict[str, str | None] = {}
        self.d_steps: list[dict[str, Any]] = []
        self.p_edges: list[tuple[str, str, int]] = []
        self.p_cost: int = 0
        self.p_steps: list[dict[str, Any]] = []

        self._build_ui()
        self._load_figure("Figure 1")

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(12)

        hdr = QVBoxLayout()
        t = QLabel("Problem 4: Dijkstra's Shortest Path & Prim's MST (Figures 1 & 2)")
        t.setObjectName("TitleLabel")
        s = QLabel("Step through vertex settling, edge relaxations, target path reconstruction (A -> L), Prim's MST growth, and adjacency matrices.")
        s.setObjectName("SubtitleLabel")
        hdr.addWidget(t)
        hdr.addWidget(s)
        root.addLayout(hdr)

        ctrl = _make_card()
        ctrl_outer = QVBoxLayout(ctrl)
        ctrl_outer.setContentsMargins(14, 10, 14, 10)
        ctrl_outer.setSpacing(8)

        cl = QHBoxLayout()
        cl.setSpacing(8)

        self.btn_fig1 = QPushButton("Figure 1 (A-L)")
        self.btn_fig1.setCheckable(True)
        self.btn_fig1.setChecked(True)
        self.btn_fig1.clicked.connect(lambda: self._load_figure("Figure 1"))

        self.btn_fig2 = QPushButton("Figure 2 (A-J)")
        self.btn_fig2.setCheckable(True)
        self.btn_fig2.clicked.connect(lambda: self._load_figure("Figure 2"))

        self.fig_group = QButtonGroup(self)
        self.fig_group.addButton(self.btn_fig1)
        self.fig_group.addButton(self.btn_fig2)

        cl.addWidget(self.btn_fig1)
        cl.addWidget(self.btn_fig2)
        cl.addSpacing(10)

        self.btn_dijk = QPushButton("Dijkstra")
        self.btn_dijk.setCheckable(True)
        self.btn_dijk.setChecked(True)
        self.btn_dijk.clicked.connect(lambda: self._set_algo("Dijkstra"))

        self.btn_prim = QPushButton("Prim MST")
        self.btn_prim.setCheckable(True)
        self.btn_prim.clicked.connect(lambda: self._set_algo("Prim"))

        self.algo_group = QButtonGroup(self)
        self.algo_group.addButton(self.btn_dijk)
        self.algo_group.addButton(self.btn_prim)

        cl.addWidget(self.btn_dijk)
        cl.addWidget(self.btn_prim)
        cl.addSpacing(8)

        cl.addWidget(QLabel("Start:"))
        self.start_combo = QComboBox()
        self.start_combo.currentTextChanged.connect(self._on_start_change)
        cl.addWidget(self.start_combo)

        cl.addWidget(QLabel("End:"))
        self.target_combo = QComboBox()
        self.target_combo.currentTextChanged.connect(self._on_target_change)
        cl.addWidget(self.target_combo)
        cl.addStretch()
        ctrl_outer.addLayout(cl)

        row2 = QHBoxLayout()
        row2.setSpacing(8)
        self.btn_prev = QPushButton("Prev")
        self.btn_prev.clicked.connect(self.step_prev)
        self.btn_play = QPushButton("Play")
        self.btn_play.setObjectName("PrimaryBtn")
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_next = QPushButton("Next")
        self.btn_next.clicked.connect(self.step_next)
        self.btn_final = QPushButton("Show Final")
        self.btn_final.setObjectName("SuccessBtn")
        self.btn_final.clicked.connect(self.show_final)
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.clicked.connect(self.reset_steps)

        for b in (self.btn_prev, self.btn_play, self.btn_next, self.btn_final, self.btn_reset):
            row2.addWidget(b)
        row2.addSpacing(10)
        speed_box, self.speed_slider, self.lbl_speed, self._get_interval = _make_speed_control(
            self.timer, default_ms=750
        )
        row2.addWidget(speed_box)
        row2.addStretch()
        ctrl_outer.addLayout(row2)
        root.addWidget(ctrl)

        split = QSplitter(Qt.Orientation.Horizontal)

        canvas_card = _make_card()
        c_lay = QVBoxLayout(canvas_card)
        c_lay.setContentsMargins(10, 10, 10, 10)
        self.canvas = GraphCanvas()
        self.canvas.node_clicked.connect(self._on_canvas_node_clicked)
        c_lay.addWidget(self.canvas)

        right_tabs = QTabWidget()
        trace_tab = QWidget()
        t_lay = QVBoxLayout(trace_tab)
        t_lay.setContentsMargins(12, 12, 12, 12)
        t_lay.setSpacing(10)

        kpi_row = QHBoxLayout()
        k1, self.lbl_kpi_step = _make_kpi_card("Step", "12 / 12", "#38BDF8")
        k2, self.lbl_kpi_cost = _make_kpi_card("A -> L Cost", "20", "#EF4444")
        self.lbl_kpi_cost_title = k2.findChild(QLabel, "MutedLabel")
        k3, self.lbl_kpi_mst = _make_kpi_card("Prim MST Cost", "35", "#10B981")
        kpi_row.addWidget(k1)
        kpi_row.addWidget(k2)
        kpi_row.addWidget(k3)
        t_lay.addLayout(kpi_row)

        self.lbl_step_detail = QLabel("")
        self.lbl_step_detail.setWordWrap(True)
        self.lbl_step_detail.setObjectName("CodeBoxAmber")
        t_lay.addWidget(self.lbl_step_detail)

        self.result_table = QTableWidget(0, 3)
        self.result_table.verticalHeader().setVisible(False)
        hdr_res = self.result_table.horizontalHeader()
        hdr_res.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hdr_res.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hdr_res.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        t_lay.addWidget(self.result_table, 1)

        matrix_tab = QWidget()
        m_lay = QVBoxLayout(matrix_tab)
        m_lay.setContentsMargins(10, 10, 10, 10)
        self.matrix_table = QTableWidget(0, 0)
        m_lay.addWidget(self.matrix_table)

        right_tabs.addTab(trace_tab, "Step Trace && Results")
        right_tabs.addTab(matrix_tab, "Adjacency Matrix")

        split.addWidget(canvas_card)
        split.addWidget(right_tabs)
        split.setStretchFactor(0, 6)
        split.setStretchFactor(1, 5)
        root.addWidget(split, 1)

    def _recompute_algorithms(self) -> None:
        self.d_distances, self.d_preds, self.d_steps = dijkstra(
            self.vertices, self.adj, start=self.start_vertex
        )
        self.p_edges, self.p_cost, self.p_steps = prim_mst(
            self.vertices, self.adj, start=self.start_vertex
        )

    def _load_figure(self, name: str) -> None:
        self._stop_timer()
        self.figure_name = name
        self.btn_fig1.setChecked(name == "Figure 1")
        self.btn_fig2.setChecked(name == "Figure 2")
        if name == "Figure 1":
            self.vertices = FIGURE_1_VERTICES
            self.edges = FIGURE_1_EDGES
            self.norm_coords = FIG1_NORM_COORDS
            default_target = "L"
        else:
            self.vertices = FIGURE_2_VERTICES
            self.edges = FIGURE_2_EDGES
            self.norm_coords = FIG2_NORM_COORDS
            default_target = "J"

        self.start_vertex = "A"
        self.adj = build_adjacency_list(self.vertices, self.edges)
        self.matrix = build_adjacency_matrix(self.vertices, self.edges)
        self._recompute_algorithms()

        self.start_combo.blockSignals(True)
        self.start_combo.clear()
        self.start_combo.addItems(self.vertices)
        self.start_combo.setCurrentText(self.start_vertex)
        self.start_combo.blockSignals(False)

        self.target_combo.blockSignals(True)
        self.target_combo.clear()
        self.target_combo.addItems(self.vertices)
        self.target_combo.setCurrentText(default_target)
        self.target_combo.blockSignals(False)

        self._populate_matrix_table()
        self.step_idx = 0
        self._refresh()

    def _set_algo(self, algo: str) -> None:
        self._stop_timer()
        self.algo_mode = algo
        self.btn_dijk.setChecked(algo == "Dijkstra")
        self.btn_prim.setChecked(algo == "Prim")
        self.step_idx = 0
        self._refresh()

    def _on_start_change(self, vertex: str) -> None:
        if not vertex or vertex not in self.vertices:
            return
        self._stop_timer()
        self.start_vertex = vertex
        self._recompute_algorithms()
        self.step_idx = 0
        self._refresh()

    def _on_target_change(self, _txt: str) -> None:
        self._stop_timer()
        self.step_idx = 0
        self._refresh()

    def _on_canvas_node_clicked(self, vertex: str, role: str) -> None:
        if role == "start":
            self.start_combo.setCurrentText(vertex)
        else:
            self.target_combo.setCurrentText(vertex)

    def _populate_matrix_table(self) -> None:
        n = len(self.vertices)
        self.matrix_table.setRowCount(n)
        self.matrix_table.setColumnCount(n)
        self.matrix_table.setHorizontalHeaderLabels(self.vertices)
        self.matrix_table.setVerticalHeaderLabels(self.vertices)
        self.matrix_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.matrix_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        t = get_theme()
        for r in range(n):
            for c in range(n):
                val = self.matrix[r][c]
                txt = "0" if r == c else ("∞" if math.isinf(val) else str(int(val)))
                item = QTableWidgetItem(txt)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if not math.isinf(val) and r != c:
                    item.setForeground(QColor(t["matrix_edge_fg"]))
                elif math.isinf(val):
                    item.setForeground(QColor(t["muted_text"]))
                self.matrix_table.setItem(r, c, item)

    def _refresh(self) -> None:
        start = self.start_vertex
        target = self.target_combo.currentText() or self.vertices[-1]
        if self.lbl_kpi_cost_title is not None:
            self.lbl_kpi_cost_title.setText(f"{start} -> {target} Cost")
        self.lbl_kpi_mst.setText(str(self.p_cost))

        if self.algo_mode == "Dijkstra":
            total_steps = len(self.d_steps)
            self.step_idx = max(0, min(self.step_idx, total_steps))
            self.lbl_kpi_step.setText(f"{self.step_idx} / {total_steps}")
            t_cost = int(self.d_distances[target])
            self.lbl_kpi_cost.setText(str(t_cost))

            if self.step_idx == 0:
                dists = {v: (0.0 if v == start else math.inf) for v in self.vertices}
                step_preds: dict[str, str | None] = {v: None for v in self.vertices}
                visited: set[str] = set()
                active_v = None
                rel_edges: set[tuple[str, str]] = set()
                detail = f"Initial state: dist[{start}] = 0, all other vertices = inf. Press Play or Next."
                banner = f"Dijkstra ({start} -> {target}): Initial state | Left-click=End, Right-click=Start"
            else:
                st = self.d_steps[self.step_idx - 1]
                dists = st["distances"]
                step_preds = st.get("predecessors", self.d_preds)
                visited = set(st["visited"])
                active_v = st["selected"]
                rel_edges = {_ek(active_v, r["neighbor"]) for r in st["relaxations"]}
                rel_desc = ", ".join(
                    f"{r['neighbor']}: {'inf' if math.isinf(r['old_dist']) else int(r['old_dist'])}->{int(r['new_dist'])}"
                    for r in st["relaxations"]
                ) or "no updates"
                detail = f"Iter {st['iteration']}: Settled {active_v} (dist={st['selected_dist']}) | Relaxed: {rel_desc}"
                if self.step_idx == total_steps:
                    final_path = " -> ".join(reconstruct_path(self.d_preds, start, target))
                    banner = f"Dijkstra Complete: {final_path} (Total Cost = {t_cost})"
                else:
                    banner = f"Dijkstra ({start} -> {target}): Step {self.step_idx}/{total_steps} | Settled {active_v}"

            self.lbl_step_detail.setText(detail)
            self.canvas.update_graph(
                vertices=self.vertices,
                edges=self.edges,
                norm_coords=self.norm_coords,
                mode="Dijkstra",
                start_vertex=start,
                target=target,
                distances=dists,
                predecessors=step_preds,
                visited=visited,
                active_vertex=active_v,
                relaxed_edges=rel_edges,
                mst_edges=[],
                active_mst_edge=None,
                is_fig2=(self.figure_name == "Figure 2"),
                status_banner=banner,
            )

            t_theme = get_theme()
            self.result_table.setHorizontalHeaderLabels(["Vertex", "Cost", f"Shortest Path from {start}"])
            self.result_table.setRowCount(len(self.vertices))
            for r, v in enumerate(self.vertices):
                path = " -> ".join(reconstruct_path(self.d_preds, start, v))
                row_vals = [f"{start} -> {v}", str(int(self.d_distances[v])), path]
                for c, val in enumerate(row_vals):
                    it = QTableWidgetItem(val)
                    if c < 2:
                        it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    if v == target:
                        it.setBackground(QColor(t_theme["target_row_bg"]))
                        it.setForeground(QColor(t_theme["target_row_fg"]))
                    self.result_table.setItem(r, c, it)
        else:
            total_steps = len(self.p_steps)
            self.step_idx = max(0, min(self.step_idx, total_steps))
            self.lbl_kpi_step.setText(f"{self.step_idx} / {total_steps}")
            self.lbl_kpi_cost.setText(f"{int(self.d_distances[target])}")

            if self.step_idx == 0:
                mst_slice: list[tuple[str, str, int]] = []
                visited = {start}
                active_e = None
                detail = f"Initial state: Start MST from vertex {start}. Press Play or Next."
                banner = f"Prim's MST (Start = {start}): Initial state"
            else:
                mst_slice = [self.p_steps[i]["edge"] for i in range(self.step_idx)]
                st = self.p_steps[self.step_idx - 1]
                visited = set(st["visited"])
                active_e = (st["edge"][0], st["edge"][1])
                detail = (
                    f"Step {st['step']}: Added edge ({st['edge'][0]}, {st['edge'][1]}) "
                    f"weight={st['edge'][2]} | Cumulative MST Cost = {st['cumulative_cost']}"
                )
                banner = f"Prim's MST (Start = {start}): Step {self.step_idx}/{total_steps} | Cost = {st['cumulative_cost']}"

            self.lbl_step_detail.setText(detail)
            self.canvas.update_graph(
                vertices=self.vertices,
                edges=self.edges,
                norm_coords=self.norm_coords,
                mode="Prim",
                start_vertex=start,
                target=target,
                distances={},
                predecessors={},
                visited=visited,
                active_vertex=None,
                relaxed_edges=set(),
                mst_edges=mst_slice,
                active_mst_edge=active_e,
                is_fig2=(self.figure_name == "Figure 2"),
                status_banner=banner,
            )

            t_theme = get_theme()
            self.result_table.setHorizontalHeaderLabels(["Step", "MST Edge (Weight)", "Cumulative Cost"])
            self.result_table.setRowCount(len(self.p_steps))
            for r, st in enumerate(self.p_steps):
                u, v, w = st["edge"]
                row_vals = [str(st["step"]), f"{u} -- {v} (w={w})", str(st["cumulative_cost"])]
                for c, val in enumerate(row_vals):
                    it = QTableWidgetItem(val)
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    if r < self.step_idx:
                        it.setForeground(QColor(t_theme["prim_step_fg"]))
                    self.result_table.setItem(r, c, it)

    def _max_steps(self) -> int:
        return len(self.d_steps) if self.algo_mode == "Dijkstra" else len(self.p_steps)

    def step_next(self) -> None:
        if self.step_idx < self._max_steps():
            self.step_idx += 1
            self._refresh()
        else:
            self._stop_timer()

    def step_prev(self) -> None:
        self._stop_timer()
        if self.step_idx > 0:
            self.step_idx -= 1
            self._refresh()

    def show_final(self) -> None:
        self._stop_timer()
        self.step_idx = self._max_steps()
        self._refresh()

    def reset_steps(self) -> None:
        self._stop_timer()
        self.step_idx = 0
        self._refresh()

    def toggle_play(self) -> None:
        if self.timer.isActive():
            self._stop_timer()
        else:
            if self.step_idx >= self._max_steps():
                self.step_idx = 0
                self._refresh()
            self.timer.start(self._get_interval())
            self.btn_play.setText("Pause")

    def _stop_timer(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
        self.btn_play.setText("Play")

    def _on_tick(self) -> None:
        if self.step_idx < self._max_steps():
            self.step_idx += 1
            self._refresh()
        else:
            self._stop_timer()


# =====================================================================
# MAIN WINDOW SHELL
# =====================================================================


class MainWindow(QMainWindow):
    """Main application window with persistent navigation sidebar."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("DSA Studio — Data Structures & Algorithms Project")
        self.resize(1380, 860)
        self.setMinimumSize(1120, 700)

        root_widget = QWidget()
        root_widget.setObjectName("MainRoot")
        self.setCentralWidget(root_widget)

        layout = QHBoxLayout(root_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Left sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(248)
        s_lay = QVBoxLayout(sidebar)
        s_lay.setContentsMargins(16, 20, 16, 18)
        s_lay.setSpacing(8)

        brand = QLabel("DSA Studio")
        brand.setObjectName("BrandTitle")
        brand_sub = QLabel("Interactive Python Visualizer")
        brand_sub.setObjectName("MutedLabel")
        s_lay.addWidget(brand)
        s_lay.addWidget(brand_sub)
        s_lay.addSpacing(14)

        self.stack_widget = QStackedWidget()
        self.stack_page = StackPage()
        self.hanoi_page = HanoiPage()
        self.tree_page = TreePage()
        self.huffman_page = HuffmanPage()
        self.graph_page = GraphPage()

        pages: list[tuple[str, QWidget]] = [
            ("Stack ADT Playground", self.stack_page),
            ("1. Tower of Hanoi", self.hanoi_page),
            ("2. Binary Tree Traversals", self.tree_page),
            ("3. Huffman Coding", self.huffman_page),
            ("4. Dijkstra && Prim Graphs", self.graph_page),
        ]

        self.nav_group = QButtonGroup(self)
        self.nav_buttons: list[QPushButton] = []
        for idx, (label, page) in enumerate(pages):
            self.stack_widget.addWidget(page)
            btn = QPushButton(label)
            btn.setObjectName("NavBtn")
            btn.setCheckable(True)
            if idx == 0:
                btn.setChecked(True)
            btn.clicked.connect(lambda _chk, i=idx: self.switch_page(i))
            self.nav_group.addButton(btn)
            self.nav_buttons.append(btn)
            s_lay.addWidget(btn)

        s_lay.addStretch()

        self.btn_theme = QPushButton("Light Mode")
        self.btn_theme.clicked.connect(self.toggle_theme)
        s_lay.addWidget(self.btn_theme)
        s_lay.addSpacing(6)

        info_card = _make_card("SubCard")
        ic_lay = QVBoxLayout(info_card)
        ic_lay.setContentsMargins(12, 10, 12, 10)
        ic_lay.setSpacing(4)
        ic_title = QLabel("Presentation Summary")
        ic_title.setObjectName("InfoTitle")
        ic_body = QLabel(
            "• Stack ADT (LIFO)\n"
            "• Recursion (2^n - 1)\n"
            "• 31-Node Tree (4 Orders)\n"
            "• Huffman (96 bits)\n"
            "• Fig 1 A->L = 20 | MST = 35\n"
            "• Fig 2 MST = 42"
        )
        ic_body.setObjectName("MutedLabel")
        ic_lay.addWidget(ic_title)
        ic_lay.addWidget(ic_body)
        s_lay.addWidget(info_card)

        layout.addWidget(sidebar)
        layout.addWidget(self.stack_widget, 1)

    def switch_page(self, index: int) -> None:
        for page in (self.stack_page, self.hanoi_page, self.tree_page, self.huffman_page, self.graph_page):
            page._stop_timer()
        self.stack_widget.setCurrentIndex(index)
        self.nav_buttons[index].setChecked(True)

    def apply_theme(self, theme_name: str) -> None:
        """Apply 'dark' or 'light' theme live across all widgets and canvases."""
        global CURRENT_THEME
        if theme_name not in THEMES:
            raise ValueError(f"Unknown theme: {theme_name!r}")
        CURRENT_THEME = theme_name
        app = QApplication.instance()
        if isinstance(app, QApplication):
            app.setStyleSheet(get_stylesheet(theme_name))
        self.btn_theme.setText("Dark Mode" if theme_name == "light" else "Light Mode")
        for lbl in self.findChildren(QLabel):
            d_acc = lbl.property("dark_accent")
            l_acc = lbl.property("light_accent")
            if d_acc and l_acc:
                col = l_acc if theme_name == "light" else d_acc
                lbl.setStyleSheet(f"color: {col}; font-size: 13pt; font-weight: bold;")
        self.graph_page._populate_matrix_table()
        self.graph_page._refresh()
        for page in (self.stack_page, self.hanoi_page, self.tree_page, self.huffman_page, self.graph_page):
            page.canvas.update()

    def toggle_theme(self) -> None:
        """Toggle between Dark Mode and Light Mode."""
        self.apply_theme("light" if CURRENT_THEME == "dark" else "dark")


def launch_gui() -> int:
    """Create the QApplication, apply styling, show MainWindow, and enter event loop."""
    app = QApplication.instance() or QApplication(sys.argv)
    ensure_fonts_loaded()
    app.setFont(QFont(FONT_UI, 10))
    app.setStyleSheet(get_stylesheet(CURRENT_THEME))
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(launch_gui())
