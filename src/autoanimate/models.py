from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ShapeInfo:
    """Metadata extracted from a python-pptx shape for animation targeting."""

    shape_id: int
    name: str
    left: int
    top: int
    width: int
    height: int
    z_index: int
    rotation: float = 0.0
    is_placeholder: bool = False

    @property
    def center_x(self) -> int:
        return self.left + self.width // 2

    @property
    def center_y(self) -> int:
        return self.top + self.height // 2


@dataclass
class AnimationEffect:
    """A single animation effect to apply to one shape."""

    target_shape_id: int
    preset_id: int
    preset_class: str  # "entr", "exit", "emph", "path"
    preset_subtype: int = 0
    duration_ms: int = 500
    delay_ms: int = 0
    trigger: str = "onClick"  # "onClick", "withPrev", "afterPrev"
    filter_name: str | None = None
    motion_path: str | None = None
    auto_reverse: bool = False
    repeat_count: int | None = None


@dataclass
class AnimationPlan:
    """Complete animation plan for one slide."""

    slide_index: int
    effects: list[AnimationEffect] = field(default_factory=list)
