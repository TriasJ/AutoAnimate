from __future__ import annotations

from autoanimate.models import ShapeInfo
from autoanimate.strategies.base import AnimationStrategy

_VALID_DIRECTIONS = {"back_to_front", "front_to_back"}


class HierarchicalStrategy(AnimationStrategy):
    def __init__(
        self,
        direction: str = "back_to_front",
        skip_placeholders: bool = True,
    ) -> None:
        if direction not in _VALID_DIRECTIONS:
            raise ValueError(
                f"Invalid direction {direction!r}; expected one of {_VALID_DIRECTIONS}"
            )
        self._direction = direction
        self._skip_placeholders = skip_placeholders

    def select_and_order(self, shapes: list[ShapeInfo]) -> list[ShapeInfo]:
        filtered = shapes
        if self._skip_placeholders:
            filtered = [s for s in filtered if not s.is_placeholder]

        reverse = self._direction == "front_to_back"
        return sorted(filtered, key=lambda s: s.z_index, reverse=reverse)
