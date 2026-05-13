"""Build the AutoAnimate PowerPoint add-in (.ppam) via COM automation.

Requires: PowerPoint installed, pywin32 (pip install pywin32).
Creates: AutoAnimate.ppam in the addin/ directory.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

try:
    import win32com.client
except ImportError:
    print("pywin32 is required: pip install pywin32")
    sys.exit(1)

ADDIN_DIR = Path(__file__).parent
VBA_DIR = ADDIN_DIR / "vba"
OUTPUT_PPTM = ADDIN_DIR / "AutoAnimate.pptm"
OUTPUT_PPAM = ADDIN_DIR / "AutoAnimate.ppam"

VBA_MODULES = [
    "AutoAnimateCore.bas",
    "AutoAnimatePresets.bas",
    "AutoAnimateRibbon.bas",
]


def main():
    print("Building AutoAnimate add-in...")
    print(f"VBA source: {VBA_DIR}")

    app = win32com.client.Dispatch("PowerPoint.Application")
    app.Visible = True

    prs = app.Presentations.Add(WithWindow=False)

    print("Importing VBA modules...")
    vba_project = prs.VBProject
    for module_file in VBA_MODULES:
        module_path = str(VBA_DIR / module_file)
        if not os.path.exists(module_path):
            print(f"  WARNING: {module_file} not found, skipping")
            continue
        vba_project.VBComponents.Import(module_path)
        print(f"  Imported {module_file}")

    # Save as .pptm first (macro-enabled)
    print(f"Saving as {OUTPUT_PPTM}...")
    prs.SaveAs(str(OUTPUT_PPTM), 25)  # ppSaveAsOpenXMLPresentationMacroEnabled = 25

    # Save as .ppam (add-in)
    print(f"Saving as {OUTPUT_PPAM}...")
    prs.SaveAs(str(OUTPUT_PPAM), 30)  # ppSaveAsOpenXMLAddin = 30

    prs.Close()
    print()
    print(f"Add-in created: {OUTPUT_PPAM}")
    print()
    print("=== Installation Instructions ===")
    print()
    print("1. Open PowerPoint")
    print("2. File > Options > Add-Ins")
    print("3. At the bottom, select 'PowerPoint Add-ins' and click 'Go...'")
    print("4. Click 'Add New...' and browse to:")
    print(f"   {OUTPUT_PPAM}")
    print("5. Click OK. The 'AutoAnimate' tab will appear in the ribbon.")
    print()
    print("NOTE: You also need to add the custom ribbon XML.")
    print("Use the Office Custom UI Editor (free tool) to open the .ppam")
    print(f"and paste the contents of: {ADDIN_DIR / 'customUI' / 'customUI14.xml'}")
    print()
    print("Alternative: Use the .pptm file directly (open it, enable macros,")
    print("and run the macros from the Developer tab > Macros menu).")


if __name__ == "__main__":
    main()
