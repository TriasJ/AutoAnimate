"""Parse user-facing slide selection expressions into 0-based indices."""

from __future__ import annotations


def parse_slide_selection(expr: str, total_slides: int) -> list[int]:
    """Parse a slide selection expression into 0-based slide indices.

    Supported expression formats:

    ============  ============================================
    Expression    Result
    ============  ============================================
    ``"all"``     ``[0, 1, ..., n-1]``
    ``"1"``       ``[0]``
    ``"1,3,5"``   ``[0, 2, 4]``
    ``"2-4"``     ``[1, 2, 3]``
    ``"1,3-5"``   ``[0, 2, 3, 4]``
    ``"last"``    ``[n-1]``
    ``"even"``    Even slide numbers (2, 4, 6 ...) -> ``[1, 3, 5, ...]``
    ``"odd"``     Odd slide numbers (1, 3, 5 ...) -> ``[0, 2, 4, ...]``
    ============  ============================================

    Numbers in the expression are **1-based** (as a user would refer to
    slides).  The returned indices are **0-based**.

    Args:
        expr: The selection expression string.
        total_slides: Total number of slides in the presentation.

    Returns:
        A sorted list of unique 0-based slide indices.

    Raises:
        ValueError: If the expression is invalid or references slides
            outside the valid range ``[1, total_slides]``.
    """
    if total_slides <= 0:
        raise ValueError(f"total_slides must be positive, got {total_slides}")

    normalized = expr.strip().lower()

    if not normalized:
        raise ValueError("Slide selection expression must not be empty")

    # --- keyword-based selections ---
    if normalized == "all":
        return list(range(total_slides))

    if normalized == "last":
        return [total_slides - 1]

    if normalized == "even":
        # Even slide *numbers* (2, 4, 6, ...) correspond to odd 0-based indices.
        return [i for i in range(total_slides) if (i + 1) % 2 == 0]

    if normalized == "odd":
        # Odd slide *numbers* (1, 3, 5, ...) correspond to even 0-based indices.
        return [i for i in range(total_slides) if (i + 1) % 2 == 1]

    # --- comma-separated tokens (numbers and/or ranges) ---
    indices: set[int] = set()

    for token in normalized.split(","):
        token = token.strip()
        if not token:
            raise ValueError(
                f"Invalid slide selection expression: {expr!r} "
                "(contains empty segment)"
            )

        if "-" in token:
            indices.update(_parse_range(token, total_slides, expr))
        else:
            indices.add(_parse_single(token, total_slides, expr))

    return sorted(indices)


def _parse_single(token: str, total_slides: int, expr: str) -> int:
    """Parse a single 1-based slide number and return its 0-based index."""
    try:
        num = int(token)
    except ValueError:
        raise ValueError(
            f"Invalid slide number {token!r} in expression: {expr!r}"
        ) from None

    if num < 1 or num > total_slides:
        raise ValueError(
            f"Slide number {num} is out of range [1, {total_slides}] "
            f"in expression: {expr!r}"
        )

    return num - 1


def _parse_range(token: str, total_slides: int, expr: str) -> list[int]:
    """Parse a range like ``"2-5"`` and return a list of 0-based indices."""
    parts = token.split("-")

    if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
        raise ValueError(
            f"Invalid range {token!r} in expression: {expr!r}"
        )

    try:
        start = int(parts[0].strip())
        end = int(parts[1].strip())
    except ValueError:
        raise ValueError(
            f"Invalid range {token!r} in expression: {expr!r}"
        ) from None

    if start > end:
        raise ValueError(
            f"Range start ({start}) is greater than end ({end}) "
            f"in expression: {expr!r}"
        )

    if start < 1 or end > total_slides:
        raise ValueError(
            f"Range {start}-{end} is out of bounds [1, {total_slides}] "
            f"in expression: {expr!r}"
        )

    return [i - 1 for i in range(start, end + 1)]
