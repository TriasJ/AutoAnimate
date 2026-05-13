"""AutoAnimate - Unified Python COM Add-in for PowerPoint.

A single add-in providing presets, effects, ordering, and motion paths.
Implements IDTExtensibility2 + IRibbonExtensibility.

Register:   python -m autoanimate.com_addin --register
Unregister: python -m autoanimate.com_addin --unregister
"""

from __future__ import annotations

import fnmatch
import math
import re
import sys
from pathlib import Path

import pythoncom
import win32com.client
import win32com.server.register

from autoanimate.motion.math_paths import (
    circle, figure_eight, lissajous, sine_wave, spiral, from_function,
)
from autoanimate.motion.presets import MOTION_PRESETS, get_motion_preset

_ADDIN_PROGID = "AutoAnimate.Connect"
_ADDIN_CLSID = "{7A3F2D1E-B4C5-4E6F-8A9D-0C1B2E3F4A5D}"
_ADDIN_DESC = "AutoAnimate - Automatic PowerPoint Animations"

# --- PowerPoint constants ---
msoAnimEffectAppear = 1
msoAnimEffectFly = 2
msoAnimEffectBlinds = 3
msoAnimEffectBox = 4
msoAnimEffectCheckerboard = 5
msoAnimEffectDiamond = 8
msoAnimEffectDissolve = 9
msoAnimEffectFade = 10
msoAnimEffectFlashOnce = 11
msoAnimEffectRandomBars = 14
msoAnimEffectSplit = 16
msoAnimEffectStrips = 18
msoAnimEffectWedge = 20
msoAnimEffectWheel = 21
msoAnimEffectWipe = 22
msoAnimEffectZoom = 23
msoAnimEffectCustom = 158

msoAnimTriggerOnPageClick = 1
msoAnimTriggerWithPrevious = 2
msoAnimTriggerAfterPrevious = 3

msoAnimDirectionUp = 1
msoAnimDirectionRight = 2
msoAnimDirectionDown = 3
msoAnimDirectionLeft = 4
msoAnimDirectionNone = 0

msoPlaceholder = 14

EFFECT_MAP = {
    "Fade": msoAnimEffectFade,
    "Appear": msoAnimEffectAppear,
    "Fly In": msoAnimEffectFly,
    "Wipe": msoAnimEffectWipe,
    "Zoom": msoAnimEffectZoom,
    "Split": msoAnimEffectSplit,
    "Blinds": msoAnimEffectBlinds,
    "Wheel": msoAnimEffectWheel,
    "Box": msoAnimEffectBox,
    "Diamond": msoAnimEffectDiamond,
    "Dissolve": msoAnimEffectDissolve,
}


# ================================================================
# Ribbon XML
# ================================================================

RIBBON_XML = '''<customUI xmlns="http://schemas.microsoft.com/office/2009/07/customui">
  <ribbon>
    <tabs>
      <tab id="tabAutoAnimate" label="AutoAnimate">

        <group id="grpPreset" label="Preset">
          <dropDown id="ddPreset" label="Preset:"
                    sizeString="WWWWWWWWWWWWWWWWW"
                    onAction="OnPresetChange" getSelectedItemID="GetPresetID">
            <item id="presetCascadeFade" label="Cascade Fade In"/>
            <item id="presetStaggerFly" label="Staggered Fly In"/>
            <item id="presetOneByOne" label="One By One (Click)"/>
            <item id="presetSimultaneous" label="Simultaneous"/>
            <item id="presetWaveAppear" label="Wave Appear"/>
            <item id="presetNone" label="(Single Effect)"/>
          </dropDown>
          <dropDown id="ddEffect" label="Effect:"
                    sizeString="WWWWWWWWWWWWW"
                    onAction="OnEffectChange" getSelectedItemID="GetEffectID">
            <item id="effFade" label="Fade"/>
            <item id="effAppear" label="Appear"/>
            <item id="effFlyIn" label="Fly In"/>
            <item id="effWipe" label="Wipe"/>
            <item id="effZoom" label="Zoom"/>
            <item id="effSplit" label="Split"/>
            <item id="effBlinds" label="Blinds"/>
            <item id="effWheel" label="Wheel"/>
          </dropDown>
        </group>

        <group id="grpOrder" label="Order">
          <dropDown id="ddOrder" label="Order:"
                    sizeString="WWWWWWWWWWWWW"
                    onAction="OnOrderChange" getSelectedItemID="GetOrderID">
            <item id="ordZOrder" label="Z-Order (Back to Front)"/>
            <item id="ordZOrderRev" label="Z-Order (Front to Back)"/>
            <item id="ordNumbered" label="By Name Number"/>
            <item id="ordFromLeft" label="From Left"/>
            <item id="ordFromRight" label="From Right"/>
            <item id="ordFromTop" label="From Top"/>
            <item id="ordFromBottom" label="From Bottom"/>
            <item id="ordFromCenter" label="From Center"/>
          </dropDown>
          <editBox id="ebFilter" label="Name Filter:"
                   sizeString="WWWWWWWWWW"
                   onChange="OnFilterChange" getText="GetFilterText"/>
        </group>

        <group id="grpTiming" label="Timing">
          <dropDown id="ddTrigger" label="Trigger:"
                    sizeString="WWWWWWWWWWWWW"
                    onAction="OnTriggerChange" getSelectedItemID="GetTriggerID">
            <item id="trigAuto" label="Auto (After Previous)"/>
            <item id="trigClick" label="On Click"/>
            <item id="trigWith" label="With Previous"/>
          </dropDown>
          <editBox id="ebDuration" label="Duration (s):"
                   sizeString="WWWWW"
                   onChange="OnDurationChange" getText="GetDurationText"/>
          <editBox id="ebStagger" label="Stagger (s):"
                   sizeString="WWWWW"
                   onChange="OnStaggerChange" getText="GetStaggerText"/>
        </group>

        <group id="grpMotion" label="Motion Path">
          <dropDown id="ddMotionPreset" label="Path:"
                    sizeString="WWWWWWWWWWWWW"
                    onAction="OnMotionChange" getSelectedItemID="GetMotionID">
            <item id="motNone" label="(None)"/>
            <item id="motCircle" label="Circle"/>
            <item id="motSineWave" label="Sine Wave"/>
            <item id="motSpiral" label="Spiral"/>
            <item id="motFigure8" label="Figure-8"/>
            <item id="motLissajous" label="Lissajous"/>
            <item id="motBounce" label="Bounce"/>
            <item id="motZigzag" label="Zigzag"/>
            <item id="motWave" label="Wave"/>
            <item id="motSpring" label="Spring"/>
            <item id="motStar" label="Star"/>
            <item id="motDiamond" label="Diamond"/>
          </dropDown>
        </group>

        <group id="grpActions" label="Actions">
          <button id="btnAnimateSlide" label="Animate Slide"
                  size="large" imageMso="AnimationGallery"
                  onAction="OnAnimateSlideClick"/>
          <button id="btnAnimateAll" label="Animate All"
                  size="large" imageMso="SlideTransitionApplyToAll"
                  onAction="OnAnimateAllClick"/>
          <separator id="sep1"/>
          <button id="btnClear" label="Clear Animations"
                  size="normal" imageMso="Delete"
                  onAction="OnClearClick"/>
          <button id="btnListShapes" label="List Shapes"
                  size="normal" imageMso="ObjectsRegroup"
                  onAction="OnListShapesClick"/>
          <button id="btnGUI" label="Custom Path GUI"
                  size="normal" imageMso="VisualBasicEditor"
                  onAction="OnGUIClick"/>
        </group>

      </tab>
    </tabs>
  </ribbon>
</customUI>'''


# ================================================================
# Shape ordering helpers
# ================================================================

def _extract_trailing_number(name: str) -> float:
    m = re.search(r"(\d+)\s*$", name)
    return float(m.group(1)) if m else 99999.0


def _shape_center(shp):
    return shp.Left + shp.Width / 2, shp.Top + shp.Height / 2


def _order_shapes(shapes: list, order_mode: str, slide_width: float, slide_height: float) -> list:
    if order_mode == "z-order":
        return shapes
    elif order_mode == "z-order-rev":
        return list(reversed(shapes))
    elif order_mode == "numbered":
        return sorted(shapes, key=lambda s: _extract_trailing_number(s.Name))
    elif order_mode == "from-left":
        return sorted(shapes, key=lambda s: s.Left)
    elif order_mode == "from-right":
        return sorted(shapes, key=lambda s: -s.Left)
    elif order_mode == "from-top":
        return sorted(shapes, key=lambda s: s.Top)
    elif order_mode == "from-bottom":
        return sorted(shapes, key=lambda s: -s.Top)
    elif order_mode == "from-center":
        cx, cy = slide_width / 2, slide_height / 2
        def dist(s):
            sx, sy = _shape_center(s)
            return math.hypot(sx - cx, sy - cy)
        return sorted(shapes, key=dist)
    return shapes


def _filter_shapes(shapes: list, pattern: str) -> list:
    if not pattern:
        return shapes
    return [s for s in shapes if fnmatch.fnmatch(s.Name, pattern)]


def _collect_shapes(slide, skip_placeholders: bool = True) -> list:
    shapes = []
    for i in range(1, slide.Shapes.Count + 1):
        shp = slide.Shapes(i)
        if skip_placeholders and shp.Type == msoPlaceholder:
            continue
        shapes.append(shp)
    return shapes


# ================================================================
# COM Add-in class
# ================================================================

class AutoAnimateAddin:
    _reg_clsid_ = _ADDIN_CLSID
    _reg_progid_ = _ADDIN_PROGID
    _reg_desc_ = _ADDIN_DESC
    _com_interfaces_ = ["IDTExtensibility2", "IRibbonExtensibility"]
    _public_methods_ = [
        # IDTExtensibility2
        "OnConnection", "OnDisconnection", "OnAddInsUpdate",
        "OnStartupComplete", "OnBeginShutdown",
        # IRibbonExtensibility
        "GetCustomUI",
        # Ribbon callbacks - Preset
        "OnPresetChange", "GetPresetID",
        "OnEffectChange", "GetEffectID",
        # Ribbon callbacks - Order
        "OnOrderChange", "GetOrderID",
        "OnFilterChange", "GetFilterText",
        # Ribbon callbacks - Timing
        "OnTriggerChange", "GetTriggerID",
        "OnDurationChange", "GetDurationText",
        "OnStaggerChange", "GetStaggerText",
        # Ribbon callbacks - Motion
        "OnMotionChange", "GetMotionID",
        # Ribbon callbacks - Actions
        "OnAnimateSlideClick", "OnAnimateAllClick",
        "OnClearClick", "OnListShapesClick", "OnGUIClick",
    ]

    def __init__(self):
        self.app = None
        self._preset = "cascade-fade"
        self._effect = "Fade"
        self._order = "z-order"
        self._trigger = "auto"
        self._filter = ""
        self._duration = 0.5
        self._stagger = 0.2
        self._motion = ""

    # --- IDTExtensibility2 ---

    def OnConnection(self, application, connectMode, addin, custom):
        self.app = application

    def OnDisconnection(self, removeMode, custom):
        self.app = None

    def OnAddInsUpdate(self, custom):
        pass

    def OnStartupComplete(self, custom):
        pass

    def OnBeginShutdown(self, custom):
        pass

    # --- IRibbonExtensibility ---

    def GetCustomUI(self, ribbonID):
        return RIBBON_XML

    # --- Preset callbacks ---

    def OnPresetChange(self, control, id, index):
        _map = {
            "presetCascadeFade": "cascade-fade",
            "presetStaggerFly": "stagger-fly",
            "presetOneByOne": "one-by-one",
            "presetSimultaneous": "simultaneous",
            "presetWaveAppear": "wave-appear",
            "presetNone": "",
        }
        self._preset = _map.get(id, "cascade-fade")

    def GetPresetID(self, control):
        return "presetCascadeFade"

    def OnEffectChange(self, control, id, index):
        _map = {
            "effFade": "Fade", "effAppear": "Appear", "effFlyIn": "Fly In",
            "effWipe": "Wipe", "effZoom": "Zoom", "effSplit": "Split",
            "effBlinds": "Blinds", "effWheel": "Wheel",
        }
        self._effect = _map.get(id, "Fade")

    def GetEffectID(self, control):
        return "effFade"

    # --- Order callbacks ---

    def OnOrderChange(self, control, id, index):
        _map = {
            "ordZOrder": "z-order", "ordZOrderRev": "z-order-rev",
            "ordNumbered": "numbered", "ordFromLeft": "from-left",
            "ordFromRight": "from-right", "ordFromTop": "from-top",
            "ordFromBottom": "from-bottom", "ordFromCenter": "from-center",
        }
        self._order = _map.get(id, "z-order")

    def GetOrderID(self, control):
        return "ordZOrder"

    def OnFilterChange(self, control, text):
        self._filter = text

    def GetFilterText(self, control):
        return self._filter

    # --- Timing callbacks ---

    def OnTriggerChange(self, control, id, index):
        _map = {"trigAuto": "auto", "trigClick": "click", "trigWith": "with"}
        self._trigger = _map.get(id, "auto")

    def GetTriggerID(self, control):
        return "trigAuto"

    def OnDurationChange(self, control, text):
        try:
            self._duration = float(text)
        except ValueError:
            pass

    def GetDurationText(self, control):
        return str(self._duration)

    def OnStaggerChange(self, control, text):
        try:
            self._stagger = float(text)
        except ValueError:
            pass

    def GetStaggerText(self, control):
        return str(self._stagger)

    # --- Motion callbacks ---

    def OnMotionChange(self, control, id, index):
        _map = {
            "motNone": "", "motCircle": "circle", "motSineWave": "sine-wave",
            "motSpiral": "spiral", "motFigure8": "figure-8",
            "motLissajous": "lissajous", "motBounce": "bounce-right",
            "motZigzag": "zigzag", "motWave": "wave", "motSpring": "spring",
            "motStar": "star-5", "motDiamond": "diamond",
        }
        self._motion = _map.get(id, "")

    def GetMotionID(self, control):
        return "motNone"

    # --- Action callbacks ---

    def OnAnimateSlideClick(self, control):
        slide = self._get_active_slide()
        if slide:
            self._animate_slide(slide)

    def OnAnimateAllClick(self, control):
        if not self.app:
            return
        for i in range(1, self.app.ActivePresentation.Slides.Count + 1):
            self._animate_slide(self.app.ActivePresentation.Slides(i))

    def OnClearClick(self, control):
        slide = self._get_active_slide()
        if not slide:
            return
        seq = slide.TimeLine.MainSequence
        while seq.Count > 0:
            seq(1).Delete()

    def OnListShapesClick(self, control):
        slide = self._get_active_slide()
        if not slide:
            return
        shapes = _collect_shapes(slide, skip_placeholders=False)
        msg = f"Slide {slide.SlideIndex} — {len(shapes)} shapes:\n\n"
        for i, shp in enumerate(shapes):
            ph = " [placeholder]" if shp.Type == msoPlaceholder else ""
            msg += f"  z={i}  id={shp.Id}  \"{shp.Name}\"{ph}\n"
        self.app.ActiveWindow.View.Slide  # ensure we're on a slide
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, msg, "AutoAnimate — Shapes", 0x40)

    def OnGUIClick(self, control):
        import subprocess
        script = Path(__file__).parent / "com_tool.py"
        subprocess.Popen([sys.executable, str(script)])

    # --- Core animation logic ---

    def _get_active_slide(self):
        if not self.app:
            return None
        try:
            return self.app.ActiveWindow.View.Slide
        except Exception:
            return None

    def _animate_slide(self, slide):
        # Clear existing
        seq = slide.TimeLine.MainSequence
        while seq.Count > 0:
            seq(1).Delete()

        # Collect and order shapes
        shapes = _collect_shapes(slide)
        shapes = _filter_shapes(shapes, self._filter)

        sw = self.app.ActivePresentation.PageSetup.SlideWidth
        sh = self.app.ActivePresentation.PageSetup.SlideHeight
        shapes = _order_shapes(shapes, self._order, sw, sh)

        if not shapes:
            return

        if self._motion:
            self._apply_motion_paths(slide, shapes)
        else:
            self._apply_effects(slide, shapes)

    def _apply_effects(self, slide, shapes: list):
        eff_id = EFFECT_MAP.get(self._effect, msoAnimEffectFade)

        for i, shp in enumerate(shapes):
            trig = self._resolve_trigger(i)

            if self._preset == "one-by-one":
                trig = msoAnimTriggerOnPageClick

            if self._preset == "simultaneous":
                trig = msoAnimTriggerOnPageClick if i == 0 else msoAnimTriggerWithPrevious

            eff = slide.TimeLine.MainSequence.AddEffect(
                Shape=shp,
                effectId=eff_id,
                trigger=trig,
            )
            eff.Timing.Duration = self._duration

            if trig == msoAnimTriggerAfterPrevious and i > 0:
                eff.Timing.TriggerDelayTime = self._stagger

            if eff_id == msoAnimEffectFly:
                eff.EffectParameters.Direction = msoAnimDirectionUp

    def _apply_motion_paths(self, slide, shapes: list):
        path_string = self._generate_motion_path()

        for i, shp in enumerate(shapes):
            trig = self._resolve_trigger(i)
            eff = slide.TimeLine.MainSequence.AddEffect(
                Shape=shp,
                effectId=msoAnimEffectCustom,
                trigger=trig,
            )
            eff.Timing.Duration = self._duration
            if trig == msoAnimTriggerAfterPrevious and i > 0:
                eff.Timing.TriggerDelayTime = self._stagger

            for j in range(1, eff.Behaviors.Count + 1):
                if eff.Behaviors(j).Type == 7:  # msoAnimTypeMotion
                    eff.Behaviors(j).MotionEffect.Path = path_string
                    break

    def _resolve_trigger(self, index: int) -> int:
        if self._trigger == "click":
            return msoAnimTriggerOnPageClick
        elif self._trigger == "with":
            return msoAnimTriggerWithPrevious if index > 0 else msoAnimTriggerOnPageClick
        else:  # auto
            return msoAnimTriggerOnPageClick if index == 0 else msoAnimTriggerAfterPrevious

    def _generate_motion_path(self) -> str:
        preset = self._motion
        math_generators = {
            "sine-wave": lambda: sine_wave(amplitude=0.1, periods=2, length=0.3),
            "spiral": lambda: spiral(initial_radius=0.02, growth=0.03, turns=3),
            "figure-8": lambda: figure_eight(scale=0.1),
            "lissajous": lambda: lissajous(scale=0.1),
        }
        if preset in math_generators:
            return math_generators[preset]().path
        if preset in MOTION_PRESETS:
            return get_motion_preset(preset).path
        return "M 0 0 L 0.25 0 E"


# ================================================================
# Registration
# ================================================================

def register():
    import winreg

    print("Registering AutoAnimate COM server...")
    win32com.server.register.UseCommandLine(AutoAnimateAddin)

    reg_path = rf"Software\Microsoft\Office\PowerPoint\Addins\{_ADDIN_PROGID}"
    print(f"Writing registry key: HKCU\\{reg_path}")

    key = winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, reg_path)
    winreg.SetValueEx(key, "Description", 0, winreg.REG_SZ, _ADDIN_DESC)
    winreg.SetValueEx(key, "FriendlyName", 0, winreg.REG_SZ, "AutoAnimate")
    winreg.SetValueEx(key, "LoadBehavior", 0, winreg.REG_DWORD, 3)
    winreg.CloseKey(key)

    print()
    print("Done. Restart PowerPoint — the AutoAnimate tab will appear in the ribbon.")
    print()
    print("Features available:")
    print("  - Presets: Cascade Fade, Staggered Fly, One-by-One, Simultaneous, Wave")
    print("  - Effects: Fade, Appear, Fly In, Wipe, Zoom, Split, Blinds, Wheel")
    print("  - Ordering: Z-Order, Numbered, From Left/Right/Top/Bottom/Center")
    print("  - Motion Paths: Circle, Sine Wave, Spiral, Figure-8, Lissajous, Bounce, ...")
    print("  - Name filtering, configurable triggers, duration, stagger")


def unregister():
    import winreg

    print("Unregistering AutoAnimate COM server...")
    sys.argv = [sys.argv[0], "--unregister"]
    win32com.server.register.UseCommandLine(AutoAnimateAddin)

    reg_path = rf"Software\Microsoft\Office\PowerPoint\Addins\{_ADDIN_PROGID}"
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, reg_path)
        print(f"Removed: HKCU\\{reg_path}")
    except FileNotFoundError:
        pass
    print("Done. Restart PowerPoint.")


if __name__ == "__main__":
    if "--register" in sys.argv:
        register()
    elif "--unregister" in sys.argv:
        unregister()
    else:
        print("AutoAnimate — Unified Python COM Add-in for PowerPoint")
        print()
        print("Usage:")
        print("  python -m autoanimate.com_addin --register     Install into PowerPoint")
        print("  python -m autoanimate.com_addin --unregister   Remove from PowerPoint")
