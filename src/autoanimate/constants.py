from __future__ import annotations


NSMAP = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

P_NS = NSMAP["p"]
A_NS = NSMAP["a"]


def qn(tag: str) -> str:
    """Convert prefixed tag to Clark notation. E.g. 'p:timing' -> '{http://...}timing'."""
    prefix, local = tag.split(":", 1)
    return f"{{{NSMAP[prefix]}}}{local}"


# --- EMU constants ---

EMU_PER_INCH = 914_400
EMU_PER_CM = 360_000
EMU_PER_PT = 12_700

# Standard 16:9 slide (13.333" x 7.5")
DEFAULT_SLIDE_WIDTH = 12_192_000
DEFAULT_SLIDE_HEIGHT = 6_858_000

# Standard 4:3 slide (10" x 7.5")
SLIDE_WIDTH_4_3 = 9_144_000
SLIDE_HEIGHT_4_3 = 6_858_000


# --- Entrance preset IDs (presetClass="entr") ---

ENTRANCE_PRESETS: dict[str, int] = {
    "appear": 1,
    "fly": 2,
    "blinds": 3,
    "box": 4,
    "checkerboard": 5,
    "diamond": 6,
    "dissolve": 7,
    "fade": 10,
    "flash_once": 11,
    "peek": 12,
    "random_bars": 14,
    "spiral": 15,
    "split": 16,
    "strips": 18,
    "wedge": 20,
    "wheel": 21,
    "wipe": 22,
    "zoom": 23,
    "random": 24,
    "float": 25,
    "grow_and_turn": 26,
    "bounce": 49,
    "swivel": 55,
}

# --- Emphasis preset IDs (presetClass="emph") ---

EMPHASIS_PRESETS: dict[str, int] = {
    "pulse": 1,
    "color_pulse": 2,
    "teeter": 3,
    "spin": 8,
    "grow_shrink": 6,
    "desaturate": 9,
    "darken": 10,
    "lighten": 11,
    "transparency": 12,
    "object_color": 13,
    "complementary_color": 14,
    "line_color": 15,
    "fill_color": 16,
}

# --- Exit preset IDs (presetClass="exit") ---

EXIT_PRESETS: dict[str, int] = {
    "disappear": 1,
    "fly_out": 2,
    "blinds_out": 3,
    "box_out": 4,
    "checkerboard_out": 5,
    "diamond_out": 6,
    "dissolve_out": 7,
    "fade_out": 10,
    "flash_once_out": 11,
    "peek_out": 12,
    "random_bars_out": 14,
    "spiral_out": 15,
    "split_out": 16,
    "strips_out": 18,
    "wedge_out": 20,
    "wheel_out": 21,
    "wipe_out": 22,
    "zoom_out": 23,
    "float_out": 25,
    "bounce_out": 49,
    "swivel_out": 55,
}


# --- Animation filter strings (for <p:animEffect filter="...">) ---

ANIM_FILTERS: dict[str, str] = {
    "fade": "fade",
    "blinds": "blinds(horizontal)",
    "box": "box(in)",
    "checkerboard": "checkerboard(across)",
    "diamond": "diamond(in)",
    "dissolve": "dissolve",
    "wipe": "wipe(right)",
    "split": "barn(inVertical)",
    "strips": "strips(downLeft)",
    "wedge": "wedge",
    "wheel": "wheel(1)",
    "zoom": "fade",  # zoom uses fade filter with scale anim
    "random_bars": "randombar(horizontal)",
}


# --- Preset subtypes (direction variants) ---

FLY_SUBTYPES: dict[str, int] = {
    "from_bottom": 4,
    "from_left": 8,
    "from_right": 2,
    "from_top": 1,
    "from_bottom_left": 12,
    "from_bottom_right": 6,
    "from_top_left": 9,
    "from_top_right": 3,
}

WIPE_SUBTYPES: dict[str, int] = {
    "from_bottom": 4,
    "from_left": 8,
    "from_right": 2,
    "from_top": 1,
}


# --- Effect categories: determines XML structure ---
# "filter" -> uses <p:animEffect filter="...">
# "fly"    -> uses <p:anim> to animate ppt_x/ppt_y from off-screen
# "appear" -> visibility <p:set> only, no animation element

EFFECT_CATEGORY: dict[int, str] = {
    1: "appear",        # Appear
    2: "fly",           # Fly In
    3: "filter",        # Blinds
    4: "filter",        # Box
    5: "filter",        # Checkerboard
    6: "filter",        # Diamond
    7: "filter",        # Dissolve
    10: "filter",       # Fade
    14: "filter",       # Random Bars
    16: "filter",       # Split
    18: "filter",       # Strips
    20: "filter",       # Wedge
    21: "filter",       # Wheel
    22: "filter",       # Wipe
    23: "filter",       # Zoom (uses fade filter)
    25: "fly",          # Float In (fly variant with fade)
}


# --- Fly-in start formulas per subtype ---
# Maps presetSubtype -> (ppt_x_start, ppt_y_start)
# #ppt_x / #ppt_y = shape's original position
# Values like "1+#ppt_h/2" mean "below the slide bottom edge"

FLY_FORMULAS: dict[int, tuple[str, str]] = {
    1:  ("#ppt_x", "0-#ppt_h/2"),            # from_top
    2:  ("1+#ppt_w/2", "#ppt_y"),            # from_right
    4:  ("#ppt_x", "1+#ppt_h/2"),            # from_bottom
    8:  ("0-#ppt_w/2", "#ppt_y"),            # from_left
    3:  ("1+#ppt_w/2", "0-#ppt_h/2"),        # from_top_right
    6:  ("1+#ppt_w/2", "1+#ppt_h/2"),        # from_bottom_right
    9:  ("0-#ppt_w/2", "0-#ppt_h/2"),        # from_top_left
    12: ("0-#ppt_w/2", "1+#ppt_h/2"),        # from_bottom_left
}
