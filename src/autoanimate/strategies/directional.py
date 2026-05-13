from __future__ import annotations

import math

from autoanimate.constants import DEFAULT_SLIDE_HEIGHT, DEFAULT_SLIDE_WIDTH
from autoanimate.models import ShapeInfo
from autoanimate.strategies.base import AnimationStrategy

_VALID_MODES = {
    "from_left",
    "from_right",
    "from_top",
    "from_bottom",
    "from_center",
    "to_point",
    "radial_cw",
}


class DirectionalStrategy(AnimationStrategy):
    def __init__(
        self,
        mode: str = "from_left",
        point: tuple[int, int] | None = None,
        skip_placeholders: bool = True,
    ) -> None:
        if mode not in _VALID_MODES:
            raise ValueError(
                f"Invalid mode {mode!r}; expected one of {_VALID_MODES}"
            )
        if mode == "to_point" and point is None:
            raise ValueError("point is required when mode is 'to_point'")
        self._mode = mode
        self._point = point
        self._skip_placeholders = skip_placeholders

    def _distance(self, shape: ShapeInfo, cx: int, cy: int) -> float:
        dx = shape.center_x - cx
        dy = shape.center_y - cy
        return math.hypot(dx, dy)

    def _angle_cw(self, shape: ShapeInfo, cx: int, cy: int) -> float:
        dx = shape.center_x - cx
        dy = shape.center_y - cy
        angle = math.atan2(dx, -dy)
        if angle < 0:
            angle += 2 * math.pi
        return angle

    def select_and_order(self, shapes: list[ShapeInfo]) -> list[ShapeInfo]:
        filtered = shapes
        if self._skip_placeholders:
            filtered = [s for s in filtered if not s.is_placeholder]

        cx = DEFAULT_SLIDE_WIDTH // 2
        cy = DEFAULT_SLIDE_HEIGHT // 2

        match self._mode:
            case "from_left":
                return sorted(filtered, key=lambda s: s.left)
            case "from_right":
                return sorted(filtered, key=lambda s: s.left, reverse=True)
            case "from_top":
                return sorted(filtered, key=lambda s: s.top)
            case "from_bottom":
                return sorted(filtered, key=lambda s: s.top, reverse=True)
            case "from_center":
                return sorted(filtered, key=lambda s: self._distance(s, cx, cy))
            case "to_point":
                px, py = self._point  # type: ignore[misc]
                return sorted(filtered, key=lambda s: self._distance(s, px, py))
            case "radial_cw":
                return sorted(filtered, key=lambda s: self._angle_cw(s, cx, cy))
            case _:  # pragma: no cover
                raise ValueError(f"Unhandled mode: {self._mode!r}")
