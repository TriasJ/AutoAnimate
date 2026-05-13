from __future__ import annotations

from autoanimate.models import ShapeInfo
from autoanimate.strategies.base import AnimationStrategy
from autoanimate.strategies.directional import DirectionalStrategy
from autoanimate.strategies.filtered import FilteredStrategy
from autoanimate.strategies.hierarchical import HierarchicalStrategy
from autoanimate.strategies.numbered import NumberedStrategy

__all__ = [
    "AnimationStrategy",
    "CompositeStrategy",
    "DirectionalStrategy",
    "FilteredStrategy",
    "HierarchicalStrategy",
    "NumberedStrategy",
    "resolve_strategy",
]

_ORDER_TO_MODE: dict[str, str] = {
    "from-left": "from_left",
    "from-right": "from_right",
    "from-top": "from_top",
    "from-bottom": "from_bottom",
    "from-center": "from_center",
    "to-point": "to_point",
    "radial": "radial_cw",
}


class CompositeStrategy(AnimationStrategy):
    def __init__(
        self,
        filter_strategy: AnimationStrategy,
        ordering_strategy: AnimationStrategy,
    ) -> None:
        self._filter_strategy = filter_strategy
        self._ordering_strategy = ordering_strategy

    def select_and_order(self, shapes: list[ShapeInfo]) -> list[ShapeInfo]:
        filtered = self._filter_strategy.select_and_order(shapes)
        return self._ordering_strategy.select_and_order(filtered)


def resolve_strategy(
    order: str = "z-order",
    direction: str = "back_to_front",
    filter_pattern: str | None = None,
    point: tuple[int, int] | None = None,
    skip_placeholders: bool = True,
) -> AnimationStrategy:
    if order == "z-order":
        ordering: AnimationStrategy = HierarchicalStrategy(
            direction=direction,
            skip_placeholders=skip_placeholders,
        )
    elif order == "numbered":
        ordering = NumberedStrategy()
    elif order in _ORDER_TO_MODE:
        ordering = DirectionalStrategy(
            mode=_ORDER_TO_MODE[order],
            point=point,
            skip_placeholders=skip_placeholders,
        )
    else:
        raise ValueError(
            f"Unknown order {order!r}; expected one of: "
            f"'z-order', 'numbered', {', '.join(repr(k) for k in _ORDER_TO_MODE)}"
        )

    if filter_pattern is not None:
        filter_strategy = FilteredStrategy(pattern=filter_pattern)
        return CompositeStrategy(filter_strategy, ordering)

    return ordering
