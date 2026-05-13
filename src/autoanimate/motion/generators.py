"""High-level motion path generators: direction, point-to-point, shape-relative, converge/diverge."""

from __future__ import annotations

import math

from autoanimate.constants import DEFAULT_SLIDE_HEIGHT, DEFAULT_SLIDE_WIDTH
from autoanimate.models import ShapeInfo
from autoanimate.motion.path_builder import MotionPathBuilder, MotionPathResult

_DIRECTION_VECTORS: dict[str, tuple[float, float]] = {
    "right": (1.0, 0.0),
    "left": (-1.0, 0.0),
    "up": (0.0, -1.0),
    "down": (0.0, 1.0),
    "up_right": (0.7071, -0.7071),
    "up_left": (-0.7071, -0.7071),
    "down_right": (0.7071, 0.7071),
    "down_left": (-0.7071, 0.7071),
}


def direction_path(
    direction: str,
    distance: float = 0.2,
) -> MotionPathResult:
    """Straight-line path in a given direction.

    Args:
        direction: One of right, left, up, down, up_right, up_left, down_right, down_left.
        distance: Distance in normalized slide units (0-1).
    """
    vec = _DIRECTION_VECTORS.get(direction)
    if vec is None:
        raise ValueError(
            f"Unknown direction {direction!r}; expected one of: "
            f"{', '.join(sorted(_DIRECTION_VECTORS))}"
        )
    dx = vec[0] * distance
    dy = vec[1] * distance
    return MotionPathBuilder().move_to(0, 0).line_to(dx, dy).build()


def point_to_point(
    from_x_emu: int,
    from_y_emu: int,
    to_x_emu: int,
    to_y_emu: int,
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> MotionPathResult:
    """Path from one EMU position to another, normalized to slide dimensions."""
    dx = (to_x_emu - from_x_emu) / slide_width
    dy = (to_y_emu - from_y_emu) / slide_height
    return MotionPathBuilder().move_to(0, 0).line_to(dx, dy).build()


def between_shapes(
    source: ShapeInfo,
    target: ShapeInfo,
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> MotionPathResult:
    """Path from source shape center to target shape center."""
    return point_to_point(
        source.center_x, source.center_y,
        target.center_x, target.center_y,
        slide_width, slide_height,
    )


def toward_point(
    shape: ShapeInfo,
    target_x_emu: int,
    target_y_emu: int,
    fraction: float = 1.0,
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> MotionPathResult:
    """Move shape toward a target point by a fraction of the distance."""
    dx = ((target_x_emu - shape.center_x) * fraction) / slide_width
    dy = ((target_y_emu - shape.center_y) * fraction) / slide_height
    return MotionPathBuilder().move_to(0, 0).line_to(dx, dy).build()


def converge(
    shapes: list[ShapeInfo],
    focal_x_emu: int,
    focal_y_emu: int,
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> list[tuple[int, MotionPathResult]]:
    """Generate paths moving each shape toward a focal point.

    Returns list of (shape_id, MotionPathResult) pairs.
    """
    results = []
    for shape in shapes:
        path = toward_point(shape, focal_x_emu, focal_y_emu, 1.0, slide_width, slide_height)
        results.append((shape.shape_id, path))
    return results


def diverge(
    shapes: list[ShapeInfo],
    focal_x_emu: int,
    focal_y_emu: int,
    distance_factor: float = 1.0,
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> list[tuple[int, MotionPathResult]]:
    """Generate paths moving each shape away from a focal point.

    Returns list of (shape_id, MotionPathResult) pairs.
    """
    results = []
    for shape in shapes:
        dx = ((shape.center_x - focal_x_emu) * distance_factor) / slide_width
        dy = ((shape.center_y - focal_y_emu) * distance_factor) / slide_height
        path = MotionPathBuilder().move_to(0, 0).line_to(dx, dy).build()
        results.append((shape.shape_id, path))
    return results
