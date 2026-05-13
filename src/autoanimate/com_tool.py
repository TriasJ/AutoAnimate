"""Python COM companion for AutoAnimate - advanced motion path tool.

Connects to a running PowerPoint instance and adds animations via COM.
Use for custom parametric motion paths that VBA can't easily generate.
"""

from __future__ import annotations

import math
import sys
import tkinter as tk
from tkinter import ttk, messagebox

try:
    import win32com.client
except ImportError:
    print("win32com is required: pip install pywin32")
    sys.exit(1)

from autoanimate.motion.math_paths import (
    circle, figure_eight, lissajous, sine_wave, spiral, from_function,
)
from autoanimate.motion.presets import MOTION_PRESETS, get_motion_preset

# PowerPoint COM constants
msoAnimEffectCustom = 158
msoAnimTriggerOnPageClick = 1
msoAnimTriggerAfterPrevious = 3
msoAnimTriggerWithPrevious = 2


def get_powerpoint():
    try:
        return win32com.client.GetActiveObject("PowerPoint.Application")
    except Exception:
        messagebox.showerror(
            "AutoAnimate",
            "PowerPoint is not running.\nPlease open a presentation first.",
        )
        return None


def get_active_slide(app):
    try:
        return app.ActiveWindow.View.Slide
    except Exception:
        messagebox.showerror("AutoAnimate", "No active slide found.")
        return None


def apply_motion_path(shape, slide, path_string: str, duration: float, trigger: int):
    """Apply a custom motion path to a shape via COM."""
    effect = slide.TimeLine.MainSequence.AddEffect(
        Shape=shape,
        effectId=msoAnimEffectCustom,
        trigger=trigger,
    )
    effect.Timing.Duration = duration

    for i in range(1, effect.Behaviors.Count + 1):
        if effect.Behaviors(i).Type == 7:  # msoAnimTypeMotion
            effect.Behaviors(i).MotionEffect.Path = path_string
            break


class AutoAnimateGUI:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("AutoAnimate - Advanced Motion Paths")
        self.root.geometry("480x520")
        self.root.resizable(False, False)

        self._build_ui()

    def _build_ui(self) -> None:
        pad = {"padx": 8, "pady": 4}

        # Path type
        frame_path = ttk.LabelFrame(self.root, text="Motion Path")
        frame_path.pack(fill="x", **pad)

        ttk.Label(frame_path, text="Type:").grid(row=0, column=0, sticky="w", **pad)
        self.path_var = tk.StringVar(value="circle")
        path_options = sorted(MOTION_PRESETS.keys()) + [
            "sine-wave", "spiral", "figure-8", "lissajous", "custom"
        ]
        self.path_combo = ttk.Combobox(frame_path, textvariable=self.path_var,
                                        values=path_options, width=25)
        self.path_combo.grid(row=0, column=1, **pad)
        self.path_combo.bind("<<ComboboxSelected>>", self._on_path_change)

        # Parameters
        frame_params = ttk.LabelFrame(self.root, text="Parameters")
        frame_params.pack(fill="x", **pad)

        ttk.Label(frame_params, text="Duration (s):").grid(row=0, column=0, sticky="w", **pad)
        self.duration_var = tk.StringVar(value="2.0")
        ttk.Entry(frame_params, textvariable=self.duration_var, width=10).grid(row=0, column=1, **pad)

        ttk.Label(frame_params, text="Stagger (s):").grid(row=1, column=0, sticky="w", **pad)
        self.stagger_var = tk.StringVar(value="0.3")
        ttk.Entry(frame_params, textvariable=self.stagger_var, width=10).grid(row=1, column=1, **pad)

        ttk.Label(frame_params, text="Scale:").grid(row=2, column=0, sticky="w", **pad)
        self.scale_var = tk.StringVar(value="0.1")
        ttk.Entry(frame_params, textvariable=self.scale_var, width=10).grid(row=2, column=1, **pad)

        # Custom function
        frame_custom = ttk.LabelFrame(self.root, text="Custom Parametric (Python expression)")
        frame_custom.pack(fill="x", **pad)

        ttk.Label(frame_custom, text="x(t) =").grid(row=0, column=0, sticky="w", **pad)
        self.custom_x_var = tk.StringVar(value="0.1 * math.cos(3*t)")
        ttk.Entry(frame_custom, textvariable=self.custom_x_var, width=35).grid(row=0, column=1, **pad)

        ttk.Label(frame_custom, text="y(t) =").grid(row=1, column=0, sticky="w", **pad)
        self.custom_y_var = tk.StringVar(value="0.1 * math.sin(2*t)")
        ttk.Entry(frame_custom, textvariable=self.custom_y_var, width=35).grid(row=1, column=1, **pad)

        ttk.Label(frame_custom, text="t range:").grid(row=2, column=0, sticky="w", **pad)
        range_frame = ttk.Frame(frame_custom)
        range_frame.grid(row=2, column=1, **pad)
        self.t_start_var = tk.StringVar(value="0")
        self.t_end_var = tk.StringVar(value="6.283")
        ttk.Entry(range_frame, textvariable=self.t_start_var, width=8).pack(side="left")
        ttk.Label(range_frame, text=" to ").pack(side="left")
        ttk.Entry(range_frame, textvariable=self.t_end_var, width=8).pack(side="left")

        # Target
        frame_target = ttk.LabelFrame(self.root, text="Target")
        frame_target.pack(fill="x", **pad)

        self.target_var = tk.StringVar(value="selected")
        ttk.Radiobutton(frame_target, text="Selected shapes", variable=self.target_var,
                        value="selected").pack(anchor="w", **pad)
        ttk.Radiobutton(frame_target, text="All shapes on slide", variable=self.target_var,
                        value="all").pack(anchor="w", **pad)

        # Buttons
        frame_buttons = ttk.Frame(self.root)
        frame_buttons.pack(fill="x", **pad)

        ttk.Button(frame_buttons, text="Apply Motion Path",
                   command=self._apply).pack(side="left", **pad)
        ttk.Button(frame_buttons, text="Preview Path String",
                   command=self._preview).pack(side="left", **pad)

        # Status
        self.status_var = tk.StringVar(value="Ready. Open PowerPoint with a presentation.")
        ttk.Label(self.root, textvariable=self.status_var,
                  relief="sunken").pack(fill="x", side="bottom", **pad)

    def _on_path_change(self, event=None):
        pass

    def _generate_path(self) -> str:
        path_type = self.path_var.get()
        scale = float(self.scale_var.get())

        if path_type == "custom":
            return self._generate_custom_path()

        if path_type in MOTION_PRESETS:
            result = get_motion_preset(path_type)
            return result.path

        math_generators = {
            "sine-wave": lambda: sine_wave(amplitude=scale, periods=2, length=scale * 3),
            "spiral": lambda: spiral(initial_radius=scale * 0.2, growth=scale * 0.3, turns=3),
            "figure-8": lambda: figure_eight(scale=scale),
            "lissajous": lambda: lissajous(scale=scale),
        }
        if path_type in math_generators:
            result = math_generators[path_type]()
            return result.path

        return "M 0 0 L 0.25 0 E"

    def _generate_custom_path(self) -> str:
        x_expr = self.custom_x_var.get()
        y_expr = self.custom_y_var.get()
        t_start = float(self.t_start_var.get())
        t_end = float(self.t_end_var.get())

        def func(t):
            return (eval(x_expr, {"t": t, "math": math}),
                    eval(y_expr, {"t": t, "math": math}))

        result = from_function(func, t_start, t_end, steps=64)
        return result.path

    def _preview(self):
        try:
            path = self._generate_path()
            preview_len = min(len(path), 200)
            msg = f"Path string ({len(path)} chars):\n\n{path[:preview_len]}"
            if len(path) > 200:
                msg += "..."
            messagebox.showinfo("Path Preview", msg)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _apply(self):
        app = get_powerpoint()
        if not app:
            return

        slide = get_active_slide(app)
        if not slide:
            return

        try:
            path_string = self._generate_path()
        except Exception as e:
            messagebox.showerror("Error generating path", str(e))
            return

        duration = float(self.duration_var.get())
        stagger = float(self.stagger_var.get())

        shapes = self._get_target_shapes(app, slide)
        if not shapes:
            messagebox.showwarning("AutoAnimate", "No shapes selected or found.")
            return

        try:
            for i, shape in enumerate(shapes):
                trigger = msoAnimTriggerOnPageClick if i == 0 else msoAnimTriggerAfterPrevious
                apply_motion_path(shape, slide, path_string, duration, trigger)
                if i > 0:
                    last_effect = slide.TimeLine.MainSequence(slide.TimeLine.MainSequence.Count)
                    last_effect.Timing.TriggerDelayTime = stagger

            self.status_var.set(f"Applied motion path to {len(shapes)} shape(s).")
        except Exception as e:
            messagebox.showerror("Error applying animation", str(e))

    def _get_target_shapes(self, app, slide):
        shapes = []
        if self.target_var.get() == "selected":
            try:
                sel = app.ActiveWindow.Selection
                if sel.Type == 2:  # ppSelectionShapes
                    for shp in sel.ShapeRange:
                        shapes.append(shp)
            except Exception:
                pass
        if not shapes:
            for shp in slide.Shapes:
                if shp.Type != 14:  # msoPlaceholder
                    shapes.append(shp)
        return shapes

    def run(self):
        self.root.mainloop()


def main():
    gui = AutoAnimateGUI()
    gui.run()


if __name__ == "__main__":
    main()
