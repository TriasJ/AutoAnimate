"""Preset motion paths: common shapes and patterns."""

from __future__ import annotations

import math

from autoanimate.motion.path_builder import (
    CommandType,
    MotionPathBuilder,
    MotionPathResult,
    PathCommand,
    serialize_commands,
)

KAPPA = 0.5522847498  # bezier approximation constant for circles


def _circle_quadrant(
    cx: float, cy: float, r: float, quadrant: int, ar: float = 1.0
) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Return (cp1, cp2, end) for one quadrant of a circle approximation.
    ar = aspect ratio correction applied to y coordinates.
    """
    k = KAPPA * r
    angles = [
        ((cx + r, cy), (cx + r, cy - k * ar), (cx + k, cy - r * ar), (cx, cy - r * ar)),
        ((cx, cy - r * ar), (cx - k, cy - r * ar), (cx - r, cy - k * ar), (cx - r, cy)),
        ((cx - r, cy), (cx - r, cy + k * ar), (cx - k, cy + r * ar), (cx, cy + r * ar)),
        ((cx, cy + r * ar), (cx + k, cy + r * ar), (cx + r, cy + k * ar), (cx + r, cy)),
    ]
    _, cp1, cp2, end = angles[quadrant]
    return cp1, cp2, end


def line_path(dx: float, dy: float) -> MotionPathResult:
    return MotionPathBuilder().move_to(0, 0).line_to(dx, dy).build()


def line_right(distance: float = 0.25) -> MotionPathResult:
    return line_path(distance, 0)


def line_left(distance: float = 0.25) -> MotionPathResult:
    return line_path(-distance, 0)


def line_up(distance: float = 0.15) -> MotionPathResult:
    return line_path(0, -distance)


def line_down(distance: float = 0.15) -> MotionPathResult:
    return line_path(0, distance)


def line_diagonal_down_right(distance: float = 0.2) -> MotionPathResult:
    return line_path(distance, distance)


def line_diagonal_up_right(distance: float = 0.2) -> MotionPathResult:
    return line_path(distance, -distance)


def circle_path(radius: float = 0.08, aspect_ratio: float = 16 / 9) -> MotionPathResult:
    """Full circle using 4 bezier quadrants."""
    ar = aspect_ratio
    r = radius
    builder = MotionPathBuilder().move_to(r, 0)
    for q in range(4):
        cp1, cp2, end = _circle_quadrant(0, 0, r, q, ar)
        builder.curve_to(cp1, cp2, end)
    builder.close()
    return builder.build()


def diamond_path(size: float = 0.1) -> MotionPathResult:
    return (
        MotionPathBuilder()
        .move_to(0, -size)
        .line_to(size, 0)
        .line_to(0, size)
        .line_to(-size, 0)
        .close()
        .build()
    )


def triangle_path(size: float = 0.1) -> MotionPathResult:
    h = size * math.sqrt(3) / 2
    return (
        MotionPathBuilder()
        .move_to(0, -h * 2 / 3)
        .line_to(size / 2, h / 3)
        .line_to(-size / 2, h / 3)
        .close()
        .build()
    )


def square_path(size: float = 0.1) -> MotionPathResult:
    s = size / 2
    return (
        MotionPathBuilder()
        .move_to(-s, -s)
        .line_to(s, -s)
        .line_to(s, s)
        .line_to(-s, s)
        .close()
        .build()
    )


def star_path(points: int = 5, outer: float = 0.12, inner: float = 0.05) -> MotionPathResult:
    builder = MotionPathBuilder()
    for i in range(points * 2):
        angle = math.pi / 2 + i * math.pi / points
        r = outer if i % 2 == 0 else inner
        x = r * math.cos(angle)
        y = -r * math.sin(angle)
        if i == 0:
            builder.move_to(x, y)
        else:
            builder.line_to(x, y)
    builder.close()
    return builder.build()


def bounce_path(
    direction: str = "right",
    bounces: int = 3,
    distance: float = 0.25,
    height: float = 0.08,
) -> MotionPathResult:
    """Bouncing ball effect with decreasing amplitude."""
    builder = MotionPathBuilder().move_to(0, 0)
    dx_per_bounce = distance / bounces
    sign = 1 if direction in ("right", "down") else -1

    for i in range(bounces):
        bounce_height = height * (1 - i / bounces)
        mid_x = sign * dx_per_bounce * (i + 0.5)
        end_x = sign * dx_per_bounce * (i + 1)
        builder.line_to(mid_x, -bounce_height)
        builder.line_to(end_x, 0)

    return builder.build()


def zigzag_path(
    segments: int = 4, width: float = 0.06, step: float = 0.05
) -> MotionPathResult:
    builder = MotionPathBuilder().move_to(0, 0)
    for i in range(segments):
        sign = 1 if i % 2 == 0 else -1
        builder.line_to(sign * width, step * (i + 1))
    return builder.build()


def wave_path(
    amplitude: float = 0.05,
    length: float = 0.3,
    periods: float = 2.0,
    steps: int = 32,
) -> MotionPathResult:
    from autoanimate.motion.math_paths import sine_wave
    return sine_wave(amplitude=amplitude, periods=periods, length=length, steps=steps)


def spring_path(
    coils: int = 4,
    radius: float = 0.04,
    advance: float = 0.05,
    steps_per_coil: int = 16,
) -> MotionPathResult:
    from autoanimate.motion.math_paths import from_function

    def func(t: float) -> tuple[float, float]:
        x = radius * math.cos(t)
        y = advance * t / (2 * math.pi)
        return (x, y)

    return from_function(func, 0, 2 * math.pi * coils, steps=steps_per_coil * coils)


# Registry of all preset names
MOTION_PRESETS: dict[str, callable] = {
    "line-right": line_right,
    "line-left": line_left,
    "line-up": line_up,
    "line-down": line_down,
    "line-diagonal-down-right": line_diagonal_down_right,
    "line-diagonal-up-right": line_diagonal_up_right,
    "circle": circle_path,
    "diamond": diamond_path,
    "triangle": triangle_path,
    "square": square_path,
    "star-5": star_path,
    "bounce-right": bounce_path,
    "zigzag": zigzag_path,
    "wave": wave_path,
    "spring": spring_path,
}


def get_motion_preset(name: str, **kwargs) -> MotionPathResult:
    if name not in MOTION_PRESETS:
        raise ValueError(
            f"Unknown motion preset {name!r}; available: "
            f"{', '.join(sorted(MOTION_PRESETS))}"
        )
    return MOTION_PRESETS[name](**kwargs)
