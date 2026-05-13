from __future__ import annotations

from abc import ABC, abstractmethod

from autoanimate.models import ShapeInfo


class AnimationStrategy(ABC):
    @abstractmethod
    def select_and_order(self, shapes: list[ShapeInfo]) -> list[ShapeInfo]: ...
