"""Custom Stack Abstract Data Type (ADT) implementation.

Provides a LIFO (Last-In, First-Out) Stack data structure used across
Tower of Hanoi peg simulation and iterative binary tree traversals.
"""

from __future__ import annotations

from typing import Generic, Iterator, TypeVar

T = TypeVar("T")


class StackUnderflowError(IndexError):
    """Raised when attempting to pop from or peek at an empty stack."""


class Stack(Generic[T]):
    """Generic Last-In, First-Out (LIFO) Stack ADT backed by a Python list."""

    def __init__(self, name: str = "Stack", items: list[T] | None = None) -> None:
        """Initialize an empty stack or populate it bottom-to-top from *items*."""
        self.name = name
        self._items: list[T] = list(items) if items is not None else []

    def push(self, item: T) -> None:
        """Push an element onto the top of the stack in O(1) amortized time."""
        self._items.append(item)

    def pop(self) -> T:
        """Remove and return the top element, or raise StackUnderflowError."""
        if self.is_empty():
            raise StackUnderflowError(f"Cannot pop from empty stack '{self.name}'.")
        return self._items.pop()

    def peek(self) -> T:
        """Return the top element without removing it, or raise StackUnderflowError."""
        if self.is_empty():
            raise StackUnderflowError(f"Cannot peek at empty stack '{self.name}'.")
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True if the stack contains no elements."""
        return len(self._items) == 0

    def size(self) -> int:
        """Return the number of elements currently in the stack."""
        return len(self._items)

    def to_list(self) -> list[T]:
        """Return a shallow copy of the stack contents from bottom to top."""
        return list(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __bool__(self) -> bool:
        return not self.is_empty()

    def __iter__(self) -> Iterator[T]:
        return iter(self._items)

    def __repr__(self) -> str:
        return f"Stack(name={self.name!r}, items={self._items!r})"


def demo_stack() -> str:
    """Run a brief demonstration of Stack LIFO operations."""
    stack: Stack[str] = Stack(name="DemoStack")
    lines = ["=== Stack ADT Demonstration ==="]
    for value in ("First", "Second", "Third"):
        stack.push(value)
        lines.append(f"push({value!r}) -> {stack.to_list()} (size={stack.size()})")

    lines.append(f"peek() -> {stack.peek()!r}")
    while not stack.is_empty():
        popped = stack.pop()
        lines.append(f"pop()  -> {popped!r}, remaining={stack.to_list()}")
    lines.append(f"is_empty() -> {stack.is_empty()}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(demo_stack())
