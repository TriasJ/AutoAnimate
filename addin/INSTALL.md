# AutoAnimate Add-in Installation

## Option A: Automated Build (Recommended)

Requires PowerPoint installed and `pywin32`:

```bash
pip install pywin32
cd AutoAnimate/addin
python build_addin.py
```

This creates `AutoAnimate.ppam` and `AutoAnimate.pptm`.

### Adding the Ribbon

The ribbon XML must be added separately using the **Office Custom UI Editor**:

1. Download [Office RibbonX Editor](https://github.com/fernandreu/office-ribbonx-editor/releases)
2. Open `AutoAnimate.ppam` in the RibbonX Editor
3. Right-click the file > Insert Office 2010+ Custom UI Part
4. Paste the contents of `customUI/customUI14.xml`
5. Save and close

### Installing the Add-in

1. Open PowerPoint
2. **File > Options > Add-Ins**
3. At the bottom, select **PowerPoint Add-ins** > **Go...**
4. Click **Add New...** > browse to `AutoAnimate.ppam`
5. Click **OK**
6. The **AutoAnimate** tab appears in the ribbon

## Option B: Manual Setup (No Build Script)

1. Open PowerPoint, create a new blank presentation
2. Press **Alt+F11** to open the VBA Editor
3. Right-click **VBAProject** > **Import File...**
4. Import all 3 files from `addin/vba/`:
   - `AutoAnimateCore.bas`
   - `AutoAnimatePresets.bas`
   - `AutoAnimateRibbon.bas`
5. Save as `.pptm` (macro-enabled) or `.ppam` (add-in)

### Using Without Ribbon (Quick Test)

If you skip the ribbon XML, you can still run animations:

1. Open the `.pptm` file
2. Press **Alt+F11** to open VBA Editor
3. Open the **Immediate Window** (Ctrl+G)
4. Type and run:

```vba
' Cascade fade-in on the current slide
Dim sld As Slide: Set sld = ActiveWindow.View.Slide
Dim shapes As Collection: Set shapes = AutoAnimateCore.GetShapes(sld)
Dim ordered As Collection: Set ordered = AutoAnimateCore.OrderShapes(shapes, "z-order")
AutoAnimatePresets.AnimateShapes sld, ordered, "Fade", "cascade-fade", "auto", 0.5, 0.2
```

## Python COM Companion (Advanced Motion Paths)

For custom math-based motion paths (sine waves, spirals, Lissajous curves):

```bash
pip install pywin32
pip install -e .  # install autoanimate-pptx
python -m autoanimate.com_tool
```

This opens a GUI that connects to the running PowerPoint instance.
The "Advanced Tool" button in the ribbon also launches this.

## Troubleshooting

**"Macros have been disabled"**: File > Options > Trust Center > Trust Center Settings > Macro Settings > Enable all macros

**"Programmatic access to VBA project" error in build_addin.py**: File > Options > Trust Center > Trust Center Settings > Macro Settings > Check "Trust access to the VBA project object model"

**Ribbon not showing**: The customUI XML must be embedded in the file. Use the Office RibbonX Editor.
