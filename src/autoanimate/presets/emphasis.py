from __future__ import annotations

from autoanimate.constants import EMPHASIS_PRESETS
from autoanimate.models import AnimationEffect, ShapeInfo
from autoanimate.presets.registry import register_preset


@register_preset("pulse")
def pulse(
    shape: ShapeInfo,
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return [
        AnimationEffect(
            target_shape_id=shape.shape_id,
            preset_id=EMPHASIS_PRESETS["pulse"],
            preset_class="emph",
            duration_ms=duration_ms,
            delay_ms=delay_ms,
            trigger=trigger,
        )
    ]


@register_preset("spin")
def spin(
    shape: ShapeInfo,
    duration_ms: int = 1000,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return [
        AnimationEffect(
            target_shape_id=shape.shape_id,
            preset_id=EMPHASIS_PRESETS["spin"],
            preset_class="emph",
            duration_ms=duration_ms,
            delay_ms=delay_ms,
            trigger=trigger,
        )
    ]


@register_preset("grow_shrink")
def grow_shrink(
    shape: ShapeInfo,
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return [
        AnimationEffect(
            target_shape_id=shape.shape_id,
            preset_id=EMPHASIS_PRESETS["grow_shrink"],
            preset_class="emph",
            duration_ms=duration_ms,
            delay_ms=delay_ms,
            trigger=trigger,
        )
    ]
