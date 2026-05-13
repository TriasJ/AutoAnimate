from __future__ import annotations

from autoanimate.constants import EXIT_PRESETS, FLY_SUBTYPES
from autoanimate.models import AnimationEffect, ShapeInfo
from autoanimate.presets.registry import register_preset


def _exit(
    shape: ShapeInfo,
    name: str,
    *,
    subtype: int = 0,
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
    filter_name: str | None = None,
) -> list[AnimationEffect]:
    return [
        AnimationEffect(
            target_shape_id=shape.shape_id,
            preset_id=EXIT_PRESETS[name],
            preset_class="exit",
            preset_subtype=subtype,
            duration_ms=duration_ms,
            delay_ms=delay_ms,
            trigger=trigger,
            filter_name=filter_name,
        )
    ]


@register_preset("disappear")
def disappear(
    shape: ShapeInfo,
    duration_ms: int = 1,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _exit(shape, "disappear", duration_ms=duration_ms, delay_ms=delay_ms, trigger=trigger)


@register_preset("fade_out")
def fade_out(
    shape: ShapeInfo,
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _exit(
        shape, "fade_out", duration_ms=duration_ms, delay_ms=delay_ms,
        trigger=trigger, filter_name="fade",
    )


@register_preset("fly_out")
def fly_out(
    shape: ShapeInfo,
    direction: str = "from_bottom",
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    subtype = FLY_SUBTYPES.get(direction, 4)
    return _exit(
        shape, "fly_out", subtype=subtype, duration_ms=duration_ms,
        delay_ms=delay_ms, trigger=trigger,
    )
