from __future__ import annotations

from autoanimate.constants import ENTRANCE_PRESETS, FLY_SUBTYPES, WIPE_SUBTYPES
from autoanimate.models import AnimationEffect, ShapeInfo
from autoanimate.presets.registry import register_preset


def _entrance(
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
            preset_id=ENTRANCE_PRESETS[name],
            preset_class="entr",
            preset_subtype=subtype,
            duration_ms=duration_ms,
            delay_ms=delay_ms,
            trigger=trigger,
            filter_name=filter_name,
        )
    ]


@register_preset("appear")
def appear(
    shape: ShapeInfo,
    duration_ms: int = 1,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _entrance(shape, "appear", duration_ms=duration_ms, delay_ms=delay_ms, trigger=trigger)


@register_preset("fade_in")
def fade_in(
    shape: ShapeInfo,
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _entrance(
        shape, "fade", duration_ms=duration_ms, delay_ms=delay_ms,
        trigger=trigger, filter_name="fade",
    )


@register_preset("fly_in")
def fly_in(
    shape: ShapeInfo,
    direction: str = "from_bottom",
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    subtype = FLY_SUBTYPES.get(direction, 4)
    return _entrance(
        shape, "fly", subtype=subtype, duration_ms=duration_ms,
        delay_ms=delay_ms, trigger=trigger,
    )


@register_preset("wipe_in")
def wipe_in(
    shape: ShapeInfo,
    direction: str = "from_bottom",
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    subtype = WIPE_SUBTYPES.get(direction, 4)
    return _entrance(
        shape, "wipe", subtype=subtype, duration_ms=duration_ms,
        delay_ms=delay_ms, trigger=trigger, filter_name="wipe(right)",
    )


@register_preset("zoom_in")
def zoom_in(
    shape: ShapeInfo,
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _entrance(
        shape, "zoom", duration_ms=duration_ms, delay_ms=delay_ms,
        trigger=trigger, filter_name="fade",
    )


@register_preset("bounce_in")
def bounce_in(
    shape: ShapeInfo,
    duration_ms: int = 1000,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _entrance(
        shape, "bounce", duration_ms=duration_ms, delay_ms=delay_ms,
        trigger=trigger, filter_name="fade",
    )


@register_preset("split_in")
def split_in(
    shape: ShapeInfo,
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _entrance(
        shape, "split", duration_ms=duration_ms, delay_ms=delay_ms,
        trigger=trigger, filter_name="barn(inVertical)",
    )


@register_preset("float_in")
def float_in(
    shape: ShapeInfo,
    duration_ms: int = 1000,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _entrance(
        shape, "float", subtype=4, duration_ms=duration_ms,
        delay_ms=delay_ms, trigger=trigger,
    )


@register_preset("blinds_in")
def blinds_in(
    shape: ShapeInfo,
    duration_ms: int = 500,
    delay_ms: int = 0,
    trigger: str = "onClick",
) -> list[AnimationEffect]:
    return _entrance(
        shape, "blinds", duration_ms=duration_ms, delay_ms=delay_ms,
        trigger=trigger, filter_name="blinds(horizontal)",
    )
