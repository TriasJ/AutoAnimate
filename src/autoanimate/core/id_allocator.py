from __future__ import annotations


class CtnIdAllocator:
    """Allocate sequential cTn IDs for a single slide's timing tree."""

    def __init__(self, start: int = 1):
        self._next = start

    def next(self) -> int:
        val = self._next
        self._next += 1
        return val

    @property
    def count(self) -> int:
        return self._next - 1
