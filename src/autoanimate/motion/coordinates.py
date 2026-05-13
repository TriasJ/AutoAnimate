from __future__ import annotations

from autoanimate.constants import DEFAULT_SLIDE_HEIGHT, DEFAULT_SLIDE_WIDTH, EMU_PER_INCH


def emu_to_normalized(
    x_emu: int,
    y_emu: int,
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> tuple[float, float]:
    return x_emu / slide_width, y_emu / slide_height


def normalized_to_emu(
    x_norm: float,
    y_norm: float,
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> tuple[int, int]:
    return round(x_norm * slide_width), round(y_norm * slide_height)


def inches_to_emu(inches: float) -> int:
    return round(inches * EMU_PER_INCH)


def emu_to_inches(emu: int) -> float:
    return emu / EMU_PER_INCH


def shape_center_normalized(
    left: int,
    top: int,
    width: int,
    height: int,
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> tuple[float, float]:
    cx = (left + width / 2) / slide_width
    cy = (top + height / 2) / slide_height
    return cx, cy


def aspect_ratio(
    slide_width: int = DEFAULT_SLIDE_WIDTH,
    slide_height: int = DEFAULT_SLIDE_HEIGHT,
) -> float:
    return slide_width / slide_height
