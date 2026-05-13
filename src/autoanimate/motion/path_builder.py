from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class CommandType(Enum):
    MOVE = "M"
    LINE = "L"
    CURVE = "C"
    CLOSE = "Z"
    END = "E"


@dataclass
class PathCommand:
    cmd: CommandType
    points: list[tuple[float, float]] = field(default_factory=list)
    relative: bool = True


@dataclass(frozen=True)
class MotionPathResult:
    path: str
    pts_types: str
    origin: str = "layout"
    path_edit_mode: str = "relative"


def _fmt(val: float) -> str:
    """Format a coordinate value: 5 decimal places, strip trailing zeros."""
    s = f"{val:.5f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def serialize_commands(commands: list[PathCommand]) -> MotionPathResult:
    """Convert PathCommand list to OpenXML motion path string and ptsTypes."""
    if not commands:
        return MotionPathResult(path="M 0 0 E", pts_types="")

    has_start = commands[0].cmd == CommandType.MOVE
    if not has_start:
        commands = [PathCommand(CommandType.MOVE, [(0.0, 0.0)])] + commands

    has_end = commands[-1].cmd == CommandType.END
    if not has_end:
        commands = commands + [PathCommand(CommandType.END)]

    parts: list[str] = []
    pts_chars: list[str] = []

    for cmd in commands:
        letter = cmd.cmd.value
        if cmd.relative and cmd.cmd in (CommandType.MOVE, CommandType.LINE, CommandType.CURVE):
            letter = letter.lower() if not cmd.relative else letter

        if cmd.cmd in (CommandType.CLOSE, CommandType.END):
            parts.append(letter)
            continue

        coords: list[str] = []
        for x, y in cmd.points:
            coords.extend([_fmt(x), _fmt(y)])

        parts.append(f"{letter} {' '.join(coords)}")

        for _ in cmd.points:
            if cmd.cmd == CommandType.CURVE:
                pts_chars.append("a")
            else:
                pts_chars.append("A")

    return MotionPathResult(
        path=" ".join(parts),
        pts_types="".join(pts_chars),
    )


class MotionPathBuilder:
    """Fluent API for constructing motion paths."""

    def __init__(self) -> None:
        self._commands: list[PathCommand] = []

    def move_to(self, x: float, y: float) -> MotionPathBuilder:
        self._commands.append(PathCommand(CommandType.MOVE, [(x, y)]))
        return self

    def line_to(self, x: float, y: float) -> MotionPathBuilder:
        self._commands.append(PathCommand(CommandType.LINE, [(x, y)]))
        return self

    def curve_to(
        self,
        cp1: tuple[float, float],
        cp2: tuple[float, float],
        end: tuple[float, float],
    ) -> MotionPathBuilder:
        self._commands.append(PathCommand(CommandType.CURVE, [cp1, cp2, end]))
        return self

    def close(self) -> MotionPathBuilder:
        self._commands.append(PathCommand(CommandType.CLOSE))
        return self

    def build(self) -> MotionPathResult:
        return serialize_commands(list(self._commands))
