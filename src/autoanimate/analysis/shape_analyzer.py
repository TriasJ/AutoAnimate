"""Extract ShapeInfo objects from python-pptx slides."""

from __future__ import annotations

from pptx.enum.shapes import MSO_SHAPE_TYPE

from autoanimate.models import ShapeInfo


def extract_shapes(
    slide,
    flatten_groups: bool = False,
) -> list[ShapeInfo]:
    """Extract :class:`ShapeInfo` objects from a python-pptx Slide.

    Shapes are returned in z-order (XML document order).
    Z-index 0 corresponds to the backmost shape.

    Args:
        slide: A python-pptx ``Slide`` object.
        flatten_groups: If ``True``, individual shapes within group shapes
            are yielded instead of the group itself.  Nested groups are
            flattened recursively.

    Returns:
        A list of :class:`ShapeInfo` instances ordered by z-index.
    """
    results: list[ShapeInfo] = []
    _collect_shapes(slide.shapes, results, flatten_groups, z_counter=0)
    return results


def _collect_shapes(
    shapes,
    results: list[ShapeInfo],
    flatten_groups: bool,
    z_counter: int,
) -> int:
    """Recursively collect shapes into *results*.

    Returns the next available z-index value so callers can continue
    the sequence across recursive calls.
    """
    for shape in shapes:
        if flatten_groups and shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            z_counter = _collect_shapes(
                shape.shapes,
                results,
                flatten_groups,
                z_counter,
            )
            continue

        info = _shape_to_info(shape, z_counter)
        if info is not None:
            results.append(info)
            z_counter += 1

    return z_counter


def _shape_to_info(shape, z_index: int) -> ShapeInfo | None:
    """Convert a python-pptx shape to a :class:`ShapeInfo`.

    Returns ``None`` if the shape lacks explicit position or size attributes
    (some shapes such as table placeholders may have ``None`` geometry).
    """
    # Skip shapes that lack explicit position/size values.
    if any(
        getattr(shape, attr) is None
        for attr in ("left", "top", "width", "height")
    ):
        return None

    rotation = shape.rotation if shape.rotation is not None else 0.0

    is_placeholder = bool(shape.is_placeholder)

    return ShapeInfo(
        shape_id=shape.shape_id,
        name=shape.name,
        left=shape.left,
        top=shape.top,
        width=shape.width,
        height=shape.height,
        z_index=z_index,
        rotation=rotation,
        is_placeholder=is_placeholder,
    )
