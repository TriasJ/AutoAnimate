from __future__ import annotations

from typing import Callable

_PRESETS: dict[str, Callable] = {}


def register_preset(name: str):
    """Decorator to register a named animation preset."""
    def decorator(func: Callable) -> Callable:
        _PRESETS[name] = func
        return func
    return decorator


def get_preset(name: str) -> Callable:
    if name not in _PRESETS:
        raise ValueError(
            f"Unknown preset '{name}'. Available: {', '.join(sorted(_PRESETS))}"
        )
    return _PRESETS[name]


def list_presets() -> list[str]:
    return sorted(_PRESETS.keys())
