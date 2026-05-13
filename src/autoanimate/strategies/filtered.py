from __future__ import annotations

import fnmatch
import re

from autoanimate.models import ShapeInfo
from autoanimate.strategies.base import AnimationStrategy

_RE_PREFIX = "re:"


class FilteredStrategy(AnimationStrategy):
    def __init__(self, pattern: str) -> None:
        self._raw_pattern = pattern
        if pattern.startswith(_RE_PREFIX):
            self._regex = re.compile(pattern[len(_RE_PREFIX) :])
            self._use_regex = True
        else:
            self._regex = None
            self._use_regex = False

    def _matches(self, name: str) -> bool:
        if self._use_regex:
            return self._regex.search(name) is not None  # type: ignore[union-attr]
        return fnmatch.fnmatch(name, self._raw_pattern)

    def select_and_order(self, shapes: list[ShapeInfo]) -> list[ShapeInfo]:
        return [s for s in shapes if self._matches(s.name)]
