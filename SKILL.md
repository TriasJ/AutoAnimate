---
name: autoanimate
description: Automatically animate PowerPoint (.pptx) slide content. Applies entrance, emphasis, exit, and motion path animations with control over ordering, timing, filtering, and mathematical motion paths. Use when asked to animate a PPTX, add animations to slides, make shapes fade/fly/wipe in, create cascading effects, or generate motion path animations.
---

# AutoAnimate Skill

Animate PowerPoint presentations by injecting OpenXML animation timing into slide XML.

## Prerequisites

```bash
pip install -e /path/to/AutoAnimate
```

## Workflow

### Phase 1: Analyze the presentation

```bash
autoanimate input.pptx --list-shapes --slides all
```

This shows all shapes per slide with their z-order, IDs, and names.

### Phase 2: Preview the animation plan

```bash
autoanimate input.pptx --dry-run --preset cascade-fade-in --order z-order
```

### Phase 3: Apply animations

```bash
autoanimate input.pptx output.pptx --preset cascade-fade-in --order z-order
```

## Quick Reference

### Composite Presets (multi-shape)

| Preset | Description |
|--------|-------------|
| `cascade-fade-in` | Staggered fade-in, first on click |
| `staggered-fly-in` | Fly-in from direction with stagger |
| `one-by-one` | Each shape on its own click |
| `simultaneous` | All shapes at once on click |
| `wave-appear` | Quick appear with short stagger |

### Single-Shape Effects

`appear`, `fade_in`, `fly_in`, `wipe_in`, `zoom_in`, `bounce_in`, `split_in`, `float_in`, `blinds_in`, `pulse`, `spin`, `grow_shrink`, `disappear`, `fade_out`, `fly_out`

### Ordering Modes

| Mode | Description |
|------|-------------|
| `z-order` | Visual stacking order (back-to-front or front-to-back) |
| `numbered` | By trailing number in shape name |
| `from-left/right/top/bottom` | By spatial position |
| `from-center` | Distance from slide center |
| `radial` | Clockwise angle from center |
| `to-point` | Distance to a specific point |

### Motion Path Presets

`line-right`, `line-left`, `line-up`, `line-down`, `circle`, `diamond`, `triangle`, `square`, `star-5`, `bounce-right`, `zigzag`, `wave`, `spring`

### Common Patterns

```bash
# Fade in all shapes back-to-front
autoanimate input.pptx output.pptx --effect fade_in --order z-order

# Animate only shapes named "Ellipse*"
autoanimate input.pptx output.pptx --filter "Ellipse*" --preset cascade-fade-in

# Fly in from left, slides 2-4 only
autoanimate input.pptx output.pptx --effect fly_in --slides 2-4

# Circular motion path on all shapes
autoanimate input.pptx output.pptx --motion circle --duration 2000

# Click-to-advance instead of auto-play
autoanimate input.pptx output.pptx --preset one-by-one --trigger click
```

### Python API

```python
from autoanimate import animate_file

animate_file("input.pptx", "output.pptx", preset="cascade_fade_in", order="z-order")
```

### Custom Motion Paths

```python
from autoanimate.motion.math_paths import from_function
import math

# Custom parametric path
result = from_function(lambda t: (0.1 * math.cos(3*t), 0.1 * math.sin(2*t)), 0, 2*math.pi)
```
