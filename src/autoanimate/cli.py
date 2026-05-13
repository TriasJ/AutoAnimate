"""Command-line interface for AutoAnimate."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="autoanimate",
        description="Automatically animate PowerPoint slide content.",
    )
    parser.add_argument("input", help="Path to input .pptx file")
    parser.add_argument("output", nargs="?", default=None, help="Path to output .pptx file")

    slide_group = parser.add_argument_group("Slide Selection")
    slide_group.add_argument("--slides", default="all", help="Slide selection: '1,3-5', 'all', 'even', 'odd' (default: all)")

    effect_group = parser.add_argument_group("Animation Effect")
    effect_group.add_argument("--effect", default="fade_in", help="Single-shape effect name (default: fade_in)")
    effect_group.add_argument("--preset", default=None, help="Composite preset name (cascade-fade-in, one-by-one, etc.)")
    effect_group.add_argument("--duration", type=int, default=500, help="Duration in ms (default: 500)")
    effect_group.add_argument("--stagger", type=int, default=200, help="Stagger delay in ms (default: 200)")
    effect_group.add_argument("--trigger", default="auto", help="Trigger: auto, click, withPrev, afterPrev (default: auto)")

    shape_group = parser.add_argument_group("Shape Selection & Ordering")
    shape_group.add_argument("--order", default="z-order", help="Ordering: z-order, numbered, from-left, etc. (default: z-order)")
    shape_group.add_argument("--direction", default="back_to_front", help="For z-order: back-to-front or front-to-back")
    shape_group.add_argument("--filter", dest="filter_pattern", default=None, help="Name filter: glob ('Ellipse*') or regex ('re:^Arrow')")
    shape_group.add_argument("--no-skip-placeholders", action="store_true", help="Include placeholder shapes")
    shape_group.add_argument("--flatten-groups", action="store_true", help="Flatten group shapes")

    motion_group = parser.add_argument_group("Motion Paths")
    motion_group.add_argument("--motion", default=None, help="Motion path preset: line-right, circle, wave, etc.")

    advanced_group = parser.add_argument_group("Advanced")
    advanced_group.add_argument("--merge", action="store_true", help="Merge with existing animations")
    advanced_group.add_argument("--list-presets", action="store_true", help="List all available presets and exit")
    advanced_group.add_argument("--list-shapes", action="store_true", help="List shapes on selected slides and exit")
    advanced_group.add_argument("--list-motion-presets", action="store_true", help="List motion path presets and exit")
    advanced_group.add_argument("--dry-run", action="store_true", help="Show plan without modifying file")

    args = parser.parse_args(argv)

    if args.list_presets:
        _list_presets()
        return

    if args.list_motion_presets:
        _list_motion_presets()
        return

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    if args.list_shapes:
        _list_shapes(input_path, args.slides, args.flatten_groups)
        return

    if args.dry_run:
        _dry_run(args, input_path)
        return

    _run_animation(args, input_path)


def _list_presets() -> None:
    from autoanimate.presets import entrance, emphasis, exit, composite  # noqa: F401
    from autoanimate.presets.registry import list_presets

    print("Available animation presets:")
    for name in list_presets():
        print(f"  {name}")


def _list_motion_presets() -> None:
    from autoanimate.motion.presets import MOTION_PRESETS

    print("Available motion path presets:")
    for name in sorted(MOTION_PRESETS):
        print(f"  {name}")


def _list_shapes(input_path: Path, slides: str, flatten_groups: bool) -> None:
    from autoanimate.api import list_shapes

    shapes_by_slide = list_shapes(input_path, slides=slides, flatten_groups=flatten_groups)
    for slide_idx, shapes in shapes_by_slide.items():
        print(f"\nSlide {slide_idx + 1} ({len(shapes)} shapes):")
        for s in shapes:
            ph = " [placeholder]" if s.is_placeholder else ""
            print(f"  z={s.z_index:2d}  id={s.shape_id:3d}  {s.name!r:30s}{ph}")


def _dry_run(args: argparse.Namespace, input_path: Path) -> None:
    from autoanimate.api import list_shapes
    from autoanimate.strategies import resolve_strategy

    shapes_by_slide = list_shapes(input_path, slides=args.slides, flatten_groups=args.flatten_groups)
    strategy = resolve_strategy(
        order=args.order,
        direction=args.direction,
        filter_pattern=args.filter_pattern,
        skip_placeholders=not args.no_skip_placeholders,
    )

    preset_name = args.preset or args.effect
    print(f"Animation plan (dry-run):")
    print(f"  Effect/Preset: {preset_name}")
    print(f"  Order: {args.order} ({args.direction})")
    print(f"  Trigger: {args.trigger}")
    print(f"  Duration: {args.duration}ms, Stagger: {args.stagger}ms")
    if args.filter_pattern:
        print(f"  Filter: {args.filter_pattern}")
    if args.motion:
        print(f"  Motion: {args.motion}")

    for slide_idx, shapes in shapes_by_slide.items():
        ordered = strategy.select_and_order(shapes)
        print(f"\n  Slide {slide_idx + 1}: {len(ordered)} shapes to animate:")
        for i, s in enumerate(ordered):
            print(f"    {i+1}. {s.name!r} (id={s.shape_id})")


def _run_animation(args: argparse.Namespace, input_path: Path) -> None:
    from autoanimate.api import animate_file

    preset = args.preset
    if preset and "-" in preset:
        preset = preset.replace("-", "_")

    output = animate_file(
        input_path=input_path,
        output_path=args.output,
        slides=args.slides,
        preset=preset,
        effect=args.effect,
        order=args.order,
        direction=args.direction,
        filter_pattern=args.filter_pattern,
        duration_ms=args.duration,
        stagger_ms=args.stagger,
        trigger=args.trigger,
        merge=args.merge,
        skip_placeholders=not args.no_skip_placeholders,
        motion=args.motion,
        flatten_groups=args.flatten_groups,
    )
    print(f"Animated presentation saved to: {output}")


if __name__ == "__main__":
    main()
