from __future__ import annotations

import re

from autoanimate.models import ShapeInfo
from autoanimate.strategies.base import AnimationStrategy

_TRAILING_INT_RE = re.compile(r"(\d+)\s*$")


class NumberedStrategy(AnimationStrategy):
    def __init__(self, include_unnumbered: bool = False) -> None:
        self._include_unnumbered = include_unnumbered

    def select_and_order(self, shapes: list[ShapeInfo]) -> list[ShapeInfo]:
        numbered: list[tuple[int, ShapeInfo]] = []
        unnumbered: list[ShapeInfo] = []

        for shape in shapes:
            match = _TRAILING_INT_RE.search(shape.name)
            if match:
                numbered.append((int(match.group(1)), shape))
            else:
                unnumbered.append(shape)

        numbered.sort(key=lambda pair: pair[0])
        result = [shape for _, shape in numbered]

        if self._include_unnumbered:
            unnumbered.sort(key=lambda s: s.z_index)
            result.extend(unnumbered)

        return result
