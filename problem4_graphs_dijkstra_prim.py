"""Problem 4: Dijkstra's Shortest Path and Prim's MST Algorithms.

Implements adjacency matrices, Dijkstra's single-source shortest path
algorithm (from vertex A to all vertices, highlighting A -> L in Figure 1),
and Prim's Minimum Spanning Tree algorithm for both Figure 1 and Figure 2.
"""

from __future__ import annotations

import heapq
import math
from typing import Any

INF = math.inf

FIGURE_1_VERTICES: list[str] = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"
]

FIGURE_1_EDGES: list[tuple[str, str, int]] = [
    ("A", "D", 4),
    ("B", "C", 2),
    ("B", "D", 8),
    ("C", "E", 5),
    ("C", "J", 10),
    ("D", "F", 6),
    ("D", "G", 3),
    ("D", "K", 6),
    ("D", "H", 9),
    ("E", "H", 4),
    ("E", "I", 9),
    ("E", "J", 2),
    ("F", "G", 1),
    ("F", "K", 7),
    ("G", "K", 4),
    ("H", "I", 3),
    ("H", "K", 6),
    ("I", "J", 7),
    ("J", "L", 1),
]

FIGURE_2_VERTICES: list[str] = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J"
]

FIGURE_2_EDGES: list[tuple[str, str, int]] = [
    ("A", "B", 2),
    ("A", "D", 15),
    ("A", "I", 9),
    ("B", "C", 3),
    ("B", "D", 5),
    ("B", "E", 17),
    ("C", "E", 12),
    ("C", "F", 18),
    ("D", "E", 4),
    ("D", "G", 6),
    ("E", "F", 13),
    ("E", "G", 11),
    ("E", "H", 7),
    ("F", "H", 14),
    ("G", "H", 19),
    ("G", "I", 8),
    ("G", "J", 1),
    ("H", "J", 16),
    ("I", "J", 1),
]


def build_adjacency_list(
    vertices: list[str],
    edges: list[tuple[str, str, int]],
) -> dict[str, list[tuple[str, int]]]:
    """Build a sorted undirected weighted adjacency list."""
    adj: dict[str, list[tuple[str, int]]] = {v: [] for v in vertices}
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    for v in adj:
        adj[v].sort(key=lambda item: item[0])
    return adj


def build_adjacency_matrix(
    vertices: list[str],
    edges: list[tuple[str, str, int]],
) -> list[list[float]]:
    """Build an N x N undirected adjacency matrix (0 on diagonal, inf if no edge)."""
    idx = {v: i for i, v in enumerate(vertices)}
    n = len(vertices)
    matrix: list[list[float]] = [
        [0.0 if i == j else INF for j in range(n)] for i in range(n)
    ]
    for u, v, w in edges:
        i, j = idx[u], idx[v]
        matrix[i][j] = float(w)
        matrix[j][i] = float(w)
    return matrix


def format_adjacency_matrix(vertices: list[str], matrix: list[list[float]]) -> str:
    """Format an adjacency matrix with neat columns and 'inf' for missing edges."""
    header = "    " + " ".join(f"{v:>4}" for v in vertices)
    divider = "    " + "-" * (5 * len(vertices) - 1)
    rows = [header, divider]
    for i, v in enumerate(vertices):
        cells = []
        for val in matrix[i]:
            cells.append(" inf" if math.isinf(val) else f"{int(val):>4}")
        rows.append(f" {v} | " + " ".join(cells))
    return "\n".join(rows)


def dijkstra(
    vertices: list[str],
    adj: dict[str, list[tuple[str, int]]],
    start: str = "A",
) -> tuple[dict[str, float], dict[str, str | None], list[dict[str, Any]]]:
    """Run Dijkstra's algorithm from *start* and record every iteration step."""
    distances: dict[str, float] = {v: INF for v in vertices}
    predecessors: dict[str, str | None] = {v: None for v in vertices}
    distances[start] = 0.0

    visited: set[str] = set()
    heap: list[tuple[float, str]] = [(0.0, start)]
    steps: list[dict[str, Any]] = []

    while heap:
        curr_dist, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)

        relaxations: list[dict[str, Any]] = []
        for v, weight in adj[u]:
            if v in visited:
                continue
            new_dist = curr_dist + weight
            if new_dist < distances[v]:
                old_dist = distances[v]
                distances[v] = new_dist
                predecessors[v] = u
                heapq.heappush(heap, (new_dist, v))
                relaxations.append(
                    {
                        "neighbor": v,
                        "weight": weight,
                        "old_dist": old_dist,
                        "new_dist": new_dist,
                    }
                )

        steps.append(
            {
                "iteration": len(steps) + 1,
                "selected": u,
                "selected_dist": int(curr_dist),
                "relaxations": relaxations,
                "distances": dict(distances),
                "predecessors": dict(predecessors),
                "visited": sorted(visited),
            }
        )

    return distances, predecessors, steps


def reconstruct_path(
    predecessors: dict[str, str | None],
    start: str,
    target: str,
) -> list[str]:
    """Reconstruct shortest path from *start* to *target* using predecessors."""
    if target not in predecessors:
        return []
    path: list[str] = []
    curr: str | None = target
    while curr is not None:
        path.append(curr)
        if curr == start:
            break
        curr = predecessors[curr]
    path.reverse()
    if not path or path[0] != start:
        return []
    return path


def prim_mst(
    vertices: list[str],
    adj: dict[str, list[tuple[str, int]]],
    start: str = "A",
) -> tuple[list[tuple[str, str, int]], int, list[dict[str, Any]]]:
    """Run Prim's Minimum Spanning Tree algorithm starting from *start*."""
    visited: set[str] = {start}
    candidate_edges: list[tuple[int, str, str]] = []
    for neighbor, weight in adj[start]:
        heapq.heappush(candidate_edges, (weight, start, neighbor))

    mst_edges: list[tuple[str, str, int]] = []
    total_cost = 0
    steps: list[dict[str, Any]] = []

    while candidate_edges and len(visited) < len(vertices):
        weight, u, v = heapq.heappop(candidate_edges)
        if v in visited:
            continue
        visited.add(v)
        mst_edges.append((u, v, weight))
        total_cost += weight
        steps.append(
            {
                "step": len(mst_edges),
                "edge": (u, v, weight),
                "cumulative_cost": total_cost,
                "visited": sorted(visited),
            }
        )
        for nxt, nxt_w in adj[v]:
            if nxt not in visited:
                heapq.heappush(candidate_edges, (nxt_w, v, nxt))

    return mst_edges, total_cost, steps


def _format_graph_section(
    title: str,
    vertices: list[str],
    edges: list[tuple[str, str, int]],
    highlight_target: str | None = None,
) -> str:
    adj = build_adjacency_list(vertices, edges)
    matrix = build_adjacency_matrix(vertices, edges)
    distances, predecessors, d_steps = dijkstra(vertices, adj, start="A")
    mst_edges, mst_cost, p_steps = prim_mst(vertices, adj, start="A")

    lines = [
        "------------------------------------------------------------",
        f"{title} ({len(vertices)} vertices, {len(edges)} edges)",
        "------------------------------------------------------------",
        "Adjacency Matrix:",
        format_adjacency_matrix(vertices, matrix),
        "",
        "Dijkstra's Algorithm Step-by-Step (Source = A):",
    ]
    for st in d_steps:
        if st["relaxations"]:
            rel_txt = ", ".join(
                f"{r['neighbor']}: {'inf' if math.isinf(r['old_dist']) else int(r['old_dist'])}->{int(r['new_dist'])}"
                for r in st["relaxations"]
            )
        else:
            rel_txt = "no updates"
        lines.append(
            f"  Iter {st['iteration']:>2}: Visit {st['selected']} (dist={st['selected_dist']:>2}) | {rel_txt}"
        )

    lines.extend(["", "Shortest Paths from Vertex A to All Vertices:"])
    for v in vertices:
        path = reconstruct_path(predecessors, "A", v)
        cost_str = "inf" if math.isinf(distances[v]) else str(int(distances[v]))
        lines.append(f"  A -> {v}: Cost = {cost_str:>2} | Path = {' -> '.join(path)}")

    if highlight_target and highlight_target in distances:
        target_path = reconstruct_path(predecessors, "A", highlight_target)
        target_cost = int(distances[highlight_target])
        lines.extend(
            [
                "",
                f"*** Lowest Cost Path from A to {highlight_target}: "
                f"{' -> '.join(target_path)} (Total Cost = {target_cost}) ***",
            ]
        )
    elif highlight_target:
        lines.extend(
            [
                "",
                f"Note: {title} contains vertices {vertices[0]}..{vertices[-1]} "
                f"(vertex {highlight_target} is present only in Figure 1).",
            ]
        )

    lines.extend(["", "Prim's Minimum Spanning Tree (Start = A):"])
    for st in p_steps:
        u, v, w = st["edge"]
        lines.append(
            f"  Step {st['step']:>2}: Add edge ({u}, {v}) weight={w:>2} | Cumulative Cost = {st['cumulative_cost']}"
        )
    lines.append(f"Total Minimum Spanning Tree (MST) Cost: {mst_cost}")
    return "\n".join(lines)


def format_problem4_report() -> str:
    """Format complete Dijkstra and Prim output for both Figure 1 and Figure 2."""
    header = "\n".join(
        [
            "============================================================",
            "PROBLEM 4: DIJKSTRA'S SHORTEST PATH & PRIM'S MST ALGORITHMS",
            "============================================================",
        ]
    )
    sec1 = _format_graph_section(
        "Figure 1", FIGURE_1_VERTICES, FIGURE_1_EDGES, highlight_target="L"
    )
    sec2 = _format_graph_section(
        "Figure 2", FIGURE_2_VERTICES, FIGURE_2_EDGES, highlight_target="L"
    )
    return "\n\n".join([header, sec1, sec2])


def main() -> None:
    """CLI entry point for Problem 4."""
    print(format_problem4_report())


if __name__ == "__main__":
    main()
