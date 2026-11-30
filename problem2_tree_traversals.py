"""Problem 2: Binary Tree Traversals (Pre-order, In-order, Post-order, Level-order).

Constructs the 31-node complete binary tree from the assignment diagram
(nodes 1 through 31) and performs all four traversals using both recursive
and Stack/Queue-based iterative implementations.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from stack_adt import Stack


@dataclass
class TreeNode:
    """Binary tree node storing an integer value and left/right children."""

    value: int
    left: TreeNode | None = None
    right: TreeNode | None = None


def build_assignment_tree(total_nodes: int = 31) -> TreeNode:
    """Build the 1-indexed binary tree where node i has children 2i and 2i+1."""
    if total_nodes < 1:
        raise ValueError("total_nodes must be at least 1.")
    nodes = {i: TreeNode(i) for i in range(1, total_nodes + 1)}
    for i in range(1, total_nodes + 1):
        left_idx = 2 * i
        right_idx = 2 * i + 1
        if left_idx <= total_nodes:
            nodes[i].left = nodes[left_idx]
        if right_idx <= total_nodes:
            nodes[i].right = nodes[right_idx]
    return nodes[1]


def preorder_recursive(root: TreeNode | None) -> list[int]:
    """Perform Pre-order traversal (Root -> Left -> Right) recursively."""
    if root is None:
        return []
    return [root.value] + preorder_recursive(root.left) + preorder_recursive(root.right)


def preorder_iterative(root: TreeNode | None) -> list[int]:
    """Perform Pre-order traversal iteratively using our Stack ADT."""
    if root is None:
        return []
    result: list[int] = []
    stack: Stack[TreeNode] = Stack(name="PreOrderStack", items=[root])
    while not stack.is_empty():
        node = stack.pop()
        result.append(node.value)
        if node.right is not None:
            stack.push(node.right)
        if node.left is not None:
            stack.push(node.left)
    return result


def inorder_recursive(root: TreeNode | None) -> list[int]:
    """Perform In-order traversal (Left -> Root -> Right) recursively."""
    if root is None:
        return []
    return inorder_recursive(root.left) + [root.value] + inorder_recursive(root.right)


def inorder_iterative(root: TreeNode | None) -> list[int]:
    """Perform In-order traversal iteratively using our Stack ADT."""
    result: list[int] = []
    stack: Stack[TreeNode] = Stack(name="InOrderStack")
    current = root
    while current is not None or not stack.is_empty():
        while current is not None:
            stack.push(current)
            current = current.left
        current = stack.pop()
        result.append(current.value)
        current = current.right
    return result


def postorder_recursive(root: TreeNode | None) -> list[int]:
    """Perform Post-order traversal (Left -> Right -> Root) recursively."""
    if root is None:
        return []
    return postorder_recursive(root.left) + postorder_recursive(root.right) + [root.value]


def postorder_iterative(root: TreeNode | None) -> list[int]:
    """Perform Post-order traversal iteratively using two Stacks."""
    if root is None:
        return []
    work_stack: Stack[TreeNode] = Stack(name="PostOrderWork", items=[root])
    output_stack: Stack[int] = Stack(name="PostOrderOut")
    while not work_stack.is_empty():
        node = work_stack.pop()
        output_stack.push(node.value)
        if node.left is not None:
            work_stack.push(node.left)
        if node.right is not None:
            work_stack.push(node.right)

    result: list[int] = []
    while not output_stack.is_empty():
        result.append(output_stack.pop())
    return result


def levelorder_traversal(root: TreeNode | None) -> list[int]:
    """Perform Level-order (Breadth-First) traversal using a FIFO queue."""
    if root is None:
        return []
    result: list[int] = []
    queue: deque[TreeNode] = deque([root])
    while queue:
        node = queue.popleft()
        result.append(node.value)
        if node.left is not None:
            queue.append(node.left)
        if node.right is not None:
            queue.append(node.right)
    return result


def format_ascii_levels(root: TreeNode | None) -> str:
    """Format the tree level-by-level with parent-child relationships."""
    if root is None:
        return "(empty tree)"
    levels: list[str] = []
    queue: deque[TreeNode] = deque([root])
    depth = 0
    while queue:
        count = len(queue)
        vals: list[str] = []
        for _ in range(count):
            node = queue.popleft()
            vals.append(f"{node.value:>2}")
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        levels.append(f"  Level {depth}: " + "  ".join(vals))
        depth += 1
    return "\n".join(levels)


def format_tree_report(root: TreeNode) -> str:
    """Build a complete formatted report of the tree and all 4 traversals."""
    pre_rec = preorder_recursive(root)
    pre_it = preorder_iterative(root)
    in_rec = inorder_recursive(root)
    in_it = inorder_iterative(root)
    post_rec = postorder_recursive(root)
    post_it = postorder_iterative(root)
    level = levelorder_traversal(root)

    if not (pre_rec == pre_it and in_rec == in_it and post_rec == post_it):
        raise AssertionError("Mismatch between recursive and iterative traversal outputs.")

    lines = [
        "============================================================",
        "PROBLEM 2: BINARY TREE TRAVERSALS (31 Nodes)",
        "============================================================",
        "Tree Structure by Level (node i has left=2i, right=2i+1):",
        format_ascii_levels(root),
        "",
        "Traversals:",
        f"  Pre-order  (Root, Left, Right): {pre_rec}",
        f"  In-order   (Left, Root, Right): {in_rec}",
        f"  Post-order (Left, Right, Root): {post_rec}",
        f"  Level-order (Breadth-First)   : {level}",
        "",
        "Verification: Recursive == Iterative Stack results for Pre/In/Post-order (PASS)",
    ]
    return "\n".join(lines)


def main() -> None:
    """CLI entry point for Binary Tree Traversals."""
    root = build_assignment_tree(31)
    print(format_tree_report(root))


if __name__ == "__main__":
    main()
