# AutoAnimate

Automatically animate PowerPoint (.pptx) slide content via OpenXML injection.

## Installation

```bash
pip install autoanimate-pptx
```

## Quick Start

### CLI

```bash
# Cascade fade-in on all slides
autoanimate presentation.pptx output.pptx --preset cascade-fade-in

# Fly-in from bottom, z-order, only slides 2-4
autoanimate input.pptx --effect fly_in --order z-order --slides 2-4

# Animate only shapes named "Ellipse*"
autoanimate input.pptx --filter "Ellipse*" --effect fade_in

# Motion path animation
autoanimate input.pptx --motion circle --duration 2000

# List shapes for inspection
autoanimate input.pptx --list-shapes
```

### Python API

```python
from autoanimate import animate_file

animate_file(
    "input.pptx",
    "output.pptx",
    preset="cascade_fade_in",
    order="z-order",
    slides="all",
)
```

## Features

- Hierarchical animation (z-order: back-to-front or front-to-back)
- Numbered shape ordering (Shape 1 -> Shape 2 -> Shape 3)
- Name-based filtering (glob or regex patterns)
- Directional ordering (from-left, from-center, radial, to-point)
- Motion path engine with math functions (sine, circle, spiral, custom parametric)
- 10+ entrance presets (fade, fly, wipe, zoom, bounce, split, etc.)
- 5+ composite presets (cascade, stagger, one-by-one, simultaneous, wave)
- 15+ motion path presets (lines, shapes, bounce, zigzag, spring)
- Slide selection expressions (1,3-5, all, even, odd)
- Merge mode to append to existing animations
- Claude Code skill integration
