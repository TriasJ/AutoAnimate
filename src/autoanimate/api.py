"""High-level API for animating PPTX files."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation

from autoanimate.analysis.shape_analyzer import extract_shapes
from autoanimate.analysis.slide_selector import parse_slide_selection
from autoanimate.core.xml_builder import TimingTreeBuilder
from autoanimate.core.xml_injector import TimingInjector
from autoanimate.models import AnimationEffect, AnimationPlan, ShapeInfo
from autoanimate.presets import entrance, emphasis, exit, composite  # noqa: F401 - register presets
from autoanimate.presets.registry import get_preset, list_presets
from autoanimate.strategies import resolve_strategy


def animate_file(
    input_path: str | Path,
    output_path: str | Path | None = None,
    slides: str = "all",
    preset: str | None = None,
    effect: str = "fade_in",
    order: str = "z-order",
    direction: str = "back_to_front",
    filter_pattern: str | None = None,
    duration_ms: int = 500,
    stagger_ms: int = 200,
    trigger: str = "auto",
    merge: bool = False,
    skip_placeholders: bool = True,
    point: tuple[int, int] | None = None,
    motion: str | None = None,
    flatten_groups: bool = False,
) -> Path:
    """Animate a PPTX file and save the result.

    Returns the path to the output file.
    """
    input_path = Path(input_path)
    if output_path is None:
        output_path = input_path.with_stem(input_path.stem + "_animated")
    else:
        output_path = Path(output_path)

    prs = Presentation(str(input_path))
    slide_indices = parse_slide_selection(slides, len(prs.slides))
    strategy = resolve_strategy(
        order=order,
        direction=direction,
        filter_pattern=filter_pattern,
        point=point,
        skip_placeholders=skip_placeholders,
    )

    builder = TimingTreeBuilder()
    injector = TimingInjector()

    for idx in slide_indices:
        slide = prs.slides[idx]
        shapes = extract_shapes(slide, flatten_groups=flatten_groups)
        ordered_shapes = strategy.select_and_order(shapes)

        if not ordered_shapes:
            continue

        effects = _build_effects(
            ordered_shapes,
            preset=preset,
            effect=effect,
            duration_ms=duration_ms,
            stagger_ms=stagger_ms,
            trigger=trigger,
            motion=motion,
        )

        if not effects:
            continue

        timing_element = builder.build(effects)
        injector.inject(slide, timing_element, merge=merge)

    prs.save(str(output_path))
    return output_path


def _build_effects(
    shapes: list[ShapeInfo],
    preset: str | None,
    effect: str,
    duration_ms: int,
    stagger_ms: int,
    trigger: str,
    motion: str | None,
) -> list[AnimationEffect]:
    """Build animation effects from user parameters."""
    resolved_trigger = _resolve_trigger(trigger)

    if motion:
        return _build_motion_effects(shapes, motion, duration_ms, stagger_ms, resolved_trigger)

    if preset:
        preset_fn = get_preset(preset)
        import inspect
        sig = inspect.signature(preset_fn)
        params = list(sig.parameters.keys())

        if params and params[0] == "shapes":
            kwargs = {"stagger_ms": stagger_ms, "duration_ms": duration_ms}
            valid_kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}
            return preset_fn(shapes, **valid_kwargs)

    single_preset = get_preset(effect)
    effects: list[AnimationEffect] = []
    for i, shape in enumerate(shapes):
        if trigger == "auto":
            t = "onClick" if i == 0 else "afterPrev"
            delay = 0 if i == 0 else stagger_ms
        else:
            t = resolved_trigger
            delay = stagger_ms if t == "afterPrev" and i > 0 else 0

        effs = single_preset(
            shape,
            duration_ms=duration_ms,
            delay_ms=delay,
            trigger=t,
        )
        effects.extend(effs)

    return effects


def _build_motion_effects(
    shapes: list[ShapeInfo],
    motion: str,
    duration_ms: int,
    stagger_ms: int,
    trigger: str,
) -> list[AnimationEffect]:
    from autoanimate.motion.presets import get_motion_preset

    path_result = get_motion_preset(motion)
    effects: list[AnimationEffect] = []

    for i, shape in enumerate(shapes):
        t = "onClick" if i == 0 else "afterPrev"
        effects.append(
            AnimationEffect(
                target_shape_id=shape.shape_id,
                preset_id=0,
                preset_class="path",
                duration_ms=duration_ms,
                delay_ms=0 if i == 0 else stagger_ms,
                trigger=t,
                motion_path=path_result.path,
            )
        )

    return effects


def _resolve_trigger(trigger: str) -> str:
    if trigger == "auto":
        return "afterPrev"
    mapping = {
        "click": "onClick",
        "onClick": "onClick",
        "withPrev": "withPrev",
        "afterPrev": "afterPrev",
        "with": "withPrev",
        "after": "afterPrev",
    }
    return mapping.get(trigger, trigger)


def list_shapes(
    input_path: str | Path,
    slides: str = "all",
    flatten_groups: bool = False,
) -> dict[int, list[ShapeInfo]]:
    """List shapes on selected slides. Returns {slide_index: [ShapeInfo, ...]}."""
    prs = Presentation(str(input_path))
    slide_indices = parse_slide_selection(slides, len(prs.slides))
    result: dict[int, list[ShapeInfo]] = {}
    for idx in slide_indices:
        slide = prs.slides[idx]
        result[idx] = extract_shapes(slide, flatten_groups=flatten_groups)
    return result
