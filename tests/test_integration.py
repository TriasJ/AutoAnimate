"""Integration test: create a PPTX, animate it, verify XML output."""

from __future__ import annotations

import zipfile
from pathlib import Path
from xml.etree import ElementTree

import pytest
from pptx import Presentation
from pptx.util import Inches

from autoanimate.api import animate_file, list_shapes
from autoanimate.analysis.slide_selector import parse_slide_selection
from autoanimate.core.xml_builder import TimingTreeBuilder
from autoanimate.models import AnimationEffect
from autoanimate.strategies import resolve_strategy


P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


@pytest.fixture
def sample_pptx(tmp_path: Path) -> Path:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout

    slide.shapes.add_shape(1, Inches(1), Inches(1), Inches(2), Inches(1))  # Rectangle
    slide.shapes.add_shape(1, Inches(4), Inches(2), Inches(2), Inches(1))
    slide.shapes.add_shape(1, Inches(7), Inches(3), Inches(2), Inches(1))

    path = tmp_path / "test_input.pptx"
    prs.save(str(path))
    return path


def test_list_shapes(sample_pptx: Path):
    result = list_shapes(sample_pptx, slides="1")
    assert 0 in result
    shapes = result[0]
    assert len(shapes) >= 3


def test_animate_file_creates_output(sample_pptx: Path, tmp_path: Path):
    output = tmp_path / "animated.pptx"
    result = animate_file(sample_pptx, output, preset="cascade_fade_in")
    assert result == output
    assert output.exists()


def test_animated_file_has_timing_xml(sample_pptx: Path, tmp_path: Path):
    output = tmp_path / "animated.pptx"
    animate_file(sample_pptx, output, effect="fade_in")

    with zipfile.ZipFile(output) as z:
        slide_xml = z.read("ppt/slides/slide1.xml")

    root = ElementTree.fromstring(slide_xml)
    timing = root.find(f"{{{P_NS}}}timing")
    assert timing is not None, "No <p:timing> element found in slide XML"

    tn_lst = timing.find(f"{{{P_NS}}}tnLst")
    assert tn_lst is not None


def test_xml_builder_produces_valid_tree():
    effects = [
        AnimationEffect(target_shape_id=2, preset_id=10, preset_class="entr", filter_name="fade"),
        AnimationEffect(
            target_shape_id=3, preset_id=10, preset_class="entr",
            trigger="afterPrev", delay_ms=200, filter_name="fade",
        ),
    ]
    builder = TimingTreeBuilder()
    timing = builder.build(effects)

    from lxml import etree
    xml_str = etree.tostring(timing, pretty_print=True).decode()

    assert "p:timing" in xml_str or "timing" in xml_str
    assert "presetID" in xml_str
    assert "spid" in xml_str
    assert "mainSeq" in xml_str
    assert "onPrev" in xml_str
    assert "onNext" in xml_str


def test_slide_selector():
    assert parse_slide_selection("all", 5) == [0, 1, 2, 3, 4]
    assert parse_slide_selection("1", 5) == [0]
    assert parse_slide_selection("1,3,5", 5) == [0, 2, 4]
    assert parse_slide_selection("2-4", 5) == [1, 2, 3]
    assert parse_slide_selection("last", 5) == [4]
    assert parse_slide_selection("even", 4) == [1, 3]
    assert parse_slide_selection("odd", 4) == [0, 2]


def test_resolve_strategy():
    from autoanimate.models import ShapeInfo

    shapes = [
        ShapeInfo(shape_id=1, name="Shape 3", left=300, top=100, width=100, height=100, z_index=0),
        ShapeInfo(shape_id=2, name="Shape 1", left=100, top=200, width=100, height=100, z_index=1),
        ShapeInfo(shape_id=3, name="Shape 2", left=200, top=300, width=100, height=100, z_index=2),
    ]

    strat = resolve_strategy(order="numbered")
    ordered = strat.select_and_order(shapes)
    names = [s.name for s in ordered]
    assert names == ["Shape 1", "Shape 2", "Shape 3"]


def test_motion_path_builder():
    from autoanimate.motion.path_builder import MotionPathBuilder

    result = MotionPathBuilder().move_to(0, 0).line_to(0.25, 0).build()
    assert "M" in result.path
    assert "0.25" in result.path
    assert result.path.endswith("E")
