"""Parametric function motion path generators."""

from __future__ import annotations

import math
from typing import Callable

from autoanimate.motion.bezier_fit import catmull_rom_to_bezier, sample_parametric
from autoanimate.motion.path_builder import MotionPathResult, serialize_commands


def sine_wave(
    amplitude: float = 0.1,
    periods: float = 2.0,
    length: float = 0.3,
    steps: int = 48,
) -> MotionPathResult:
    def func(t: float) -> tuple[float, float]:
        x = t * length / (2 * math.pi * periods)
        y = amplitude * math.sin(t)
        return (x, y)

    points = sample_parametric(func, 0, 2 * math.pi * periods, steps)
    commands = catmull_rom_to_bezier(points, closed=False)
    return serialize_commands(commands)


def circle(
    radius: float = 0.1,
    steps: int = 32,
    aspect_correct: bool = True,
    slide_aspect: float = 16 / 9,
) -> MotionPathResult:
    def func(t: float) -> tuple[float, float]:
        x = radius * math.cos(t)
        y = radius * math.sin(t)
        if aspect_correct:
            y *= slide_aspect
        return (x, y)

    points = sample_parametric(func, 0, 2 * math.pi, steps, adaptive=False)
    commands = catmull_rom_to_bezier(points, closed=True)
    return serialize_commands(commands)


def spiral(
    initial_radius: float = 0.02,
    growth: float = 0.03,
    turns: float = 3.0,
    steps: int = 64,
    aspect_correct: bool = True,
    slide_aspect: float = 16 / 9,
) -> MotionPathResult:
    def func(t: float) -> tuple[float, float]:
        r = initial_radius + growth * t / (2 * math.pi)
        x = r * math.cos(t)
        y = r * math.sin(t)
        if aspect_correct:
            y *= slide_aspect
        return (x, y)

    points = sample_parametric(func, 0, 2 * math.pi * turns, steps, adaptive=False)
    commands = catmull_rom_to_bezier(points, closed=False)
    return serialize_commands(commands)


def parabola(
    a: float = 0.5,
    x_range: float = 0.2,
    steps: int = 32,
) -> MotionPathResult:
    def func(t: float) -> tuple[float, float]:
        x = t
        y = a * t * t
        return (x, y)

    points = sample_parametric(func, -x_range, x_range, steps, adaptive=False)
    commands = catmull_rom_to_bezier(points, closed=False)
    return serialize_commands(commands)


def lissajous(
    a_freq: float = 3.0,
    b_freq: float = 2.0,
    delta: float = math.pi / 2,
    scale: float = 0.1,
    steps: int = 64,
    aspect_correct: bool = True,
    slide_aspect: float = 16 / 9,
) -> MotionPathResult:
    def func(t: float) -> tuple[float, float]:
        x = scale * math.sin(a_freq * t + delta)
        y = scale * math.sin(b_freq * t)
        if aspect_correct:
            y *= slide_aspect
        return (x, y)

    points = sample_parametric(func, 0, 2 * math.pi, steps, adaptive=False)
    commands = catmull_rom_to_bezier(points, closed=True)
    return serialize_commands(commands)


def figure_eight(
    scale: float = 0.1,
    steps: int = 48,
    aspect_correct: bool = True,
    slide_aspect: float = 16 / 9,
) -> MotionPathResult:
    def func(t: float) -> tuple[float, float]:
        x = scale * math.sin(t)
        y = scale * math.sin(2 * t) / 2
        if aspect_correct:
            y *= slide_aspect
        return (x, y)

    points = sample_parametric(func, 0, 2 * math.pi, steps, adaptive=False)
    commands = catmull_rom_to_bezier(points, closed=True)
    return serialize_commands(commands)


def from_function(
    func: Callable[[float], tuple[float, float]],
    t_start: float = 0.0,
    t_end: float = 1.0,
    steps: int = 64,
    closed: bool = False,
) -> MotionPathResult:
    points = sample_parametric(func, t_start, t_end, steps)
    commands = catmull_rom_to_bezier(points, closed=closed)
    return serialize_commands(commands)
