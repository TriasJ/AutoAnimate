"""Catmull-Rom to cubic bezier conversion for smooth motion paths."""

from __future__ import annotations

import math

from autoanimate.motion.path_builder import CommandType, PathCommand


def catmull_rom_to_bezier(
    points: list[tuple[float, float]],
    tension: float = 0.5,
    closed: bool = False,
) -> list[PathCommand]:
    """Convert a sequence of points to cubic bezier PathCommands via Catmull-Rom.

    Returns a list starting with a MOVE to the first point, followed by CURVE
    commands, and optionally a CLOSE command.
    """
    if len(points) < 2:
        if points:
            return [PathCommand(CommandType.MOVE, [points[0]])]
        return []

    if len(points) == 2:
        return [
            PathCommand(CommandType.MOVE, [points[0]]),
            PathCommand(CommandType.LINE, [points[1]]),
        ]

    commands: list[PathCommand] = [PathCommand(CommandType.MOVE, [points[0]])]

    n = len(points)
    t = tension

    for i in range(n - 1):
        p0 = points[i - 1] if i > 0 else (
            points[-1] if closed else _reflect(points[1], points[0])
        )
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[i + 2] if i + 2 < n else (
            points[0] if closed else _reflect(points[-2], points[-1])
        )

        cp1 = (
            p1[0] + (p2[0] - p0[0]) / (6 * t),
            p1[1] + (p2[1] - p0[1]) / (6 * t),
        )
        cp2 = (
            p2[0] - (p3[0] - p1[0]) / (6 * t),
            p2[1] - (p3[1] - p1[1]) / (6 * t),
        )

        commands.append(PathCommand(CommandType.CURVE, [cp1, cp2, p2]))

    if closed:
        commands.append(PathCommand(CommandType.CLOSE))

    return commands


def _reflect(
    source: tuple[float, float], pivot: tuple[float, float]
) -> tuple[float, float]:
    return (2 * pivot[0] - source[0], 2 * pivot[1] - source[1])


def sample_parametric(
    func: callable,
    t_start: float,
    t_end: float,
    steps: int = 64,
    adaptive: bool = True,
    tolerance: float = 0.001,
) -> list[tuple[float, float]]:
    """Sample a parametric function f(t) -> (x, y) with optional adaptive refinement."""
    dt = (t_end - t_start) / steps
    points: list[tuple[float, float]] = []

    for i in range(steps + 1):
        t = t_start + i * dt
        pt = func(t)
        if _is_finite(pt):
            points.append(pt)

    if adaptive and len(points) > 2:
        points = _adaptive_refine(func, points, t_start, t_end, tolerance, depth=0)

    return points


def _adaptive_refine(
    func: callable,
    points: list[tuple[float, float]],
    t_start: float,
    t_end: float,
    tolerance: float,
    depth: int,
) -> list[tuple[float, float]]:
    if depth > 4 or len(points) > 512:
        return points

    refined: list[tuple[float, float]] = [points[0]]
    n = len(points)
    dt = (t_end - t_start) / (n - 1)

    for i in range(n - 1):
        t_mid = t_start + (i + 0.5) * dt
        mid_actual = func(t_mid)

        if not _is_finite(mid_actual):
            refined.append(points[i + 1])
            continue

        mid_interp = (
            (points[i][0] + points[i + 1][0]) / 2,
            (points[i][1] + points[i + 1][1]) / 2,
        )

        error = math.hypot(
            mid_actual[0] - mid_interp[0],
            mid_actual[1] - mid_interp[1],
        )

        if error > tolerance:
            refined.append(mid_actual)

        refined.append(points[i + 1])

    return refined


def _is_finite(pt: tuple[float, float]) -> bool:
    return math.isfinite(pt[0]) and math.isfinite(pt[1])
