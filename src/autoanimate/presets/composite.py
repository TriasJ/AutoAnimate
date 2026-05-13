from __future__ import annotations

from autoanimate.models import AnimationEffect, ShapeInfo
from autoanimate.presets.entrance import fade_in, fly_in, appear
from autoanimate.presets.registry import register_preset


@register_preset("cascade_fade_in")
def cascade_fade_in(
    shapes: list[ShapeInfo],
    stagger_ms: int = 200,
    duration_ms: int = 500,
) -> list[AnimationEffect]:
    """Staggered fade-in: first shape on click, rest follow automatically."""
    effects: list[AnimationEffect] = []
    for i, shape in enumerate(shapes):
        effs = fade_in(
            shape,
            duration_ms=duration_ms,
            delay_ms=0 if i == 0 else stagger_ms,
            trigger="onClick" if i == 0 else "afterPrev",
        )
        effects.extend(effs)
    return effects


@register_preset("staggered_fly_in")
def staggered_fly_in(
    shapes: list[ShapeInfo],
    direction: str = "from_bottom",
    stagger_ms: int = 150,
    duration_ms: int = 500,
) -> list[AnimationEffect]:
    """Staggered fly-in from a direction."""
    effects: list[AnimationEffect] = []
    for i, shape in enumerate(shapes):
        effs = fly_in(
            shape,
            direction=direction,
            duration_ms=duration_ms,
            delay_ms=0 if i == 0 else stagger_ms,
            trigger="onClick" if i == 0 else "afterPrev",
        )
        effects.extend(effs)
    return effects


@register_preset("one_by_one")
def one_by_one(
    shapes: list[ShapeInfo],
    effect_name: str = "fade_in",
    duration_ms: int = 500,
) -> list[AnimationEffect]:
    """Each shape animates on its own click."""
    from autoanimate.presets.registry import get_preset

    single_preset = get_preset(effect_name)
    effects: list[AnimationEffect] = []
    for shape in shapes:
        effs = single_preset(shape, duration_ms=duration_ms, trigger="onClick")
        effects.extend(effs)
    return effects


@register_preset("simultaneous")
def simultaneous(
    shapes: list[ShapeInfo],
    effect_name: str = "fade_in",
    duration_ms: int = 500,
) -> list[AnimationEffect]:
    """All shapes animate at once after a single click."""
    from autoanimate.presets.registry import get_preset

    single_preset = get_preset(effect_name)
    effects: list[AnimationEffect] = []
    for i, shape in enumerate(shapes):
        trigger = "onClick" if i == 0 else "withPrev"
        effs = single_preset(shape, duration_ms=duration_ms, trigger=trigger)
        effects.extend(effs)
    return effects


@register_preset("wave_appear")
def wave_appear(
    shapes: list[ShapeInfo],
    stagger_ms: int = 100,
    duration_ms: int = 300,
) -> list[AnimationEffect]:
    """Quick appear with very short stagger for a wave effect."""
    effects: list[AnimationEffect] = []
    for i, shape in enumerate(shapes):
        effs = appear(
            shape,
            duration_ms=duration_ms,
            delay_ms=0 if i == 0 else stagger_ms,
            trigger="onClick" if i == 0 else "afterPrev",
        )
        effects.extend(effs)
    return effects
