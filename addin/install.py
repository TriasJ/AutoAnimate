"""Install/uninstall the AutoAnimate .ppam add-in via Windows registry.

Run as: python install.py [install|uninstall]
Registers the .ppam so PowerPoint auto-loads it on startup.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

try:
    import winreg
except ImportError:
    print("This script requires Windows.")
    sys.exit(1)

ADDIN_NAME = "AutoAnimate"
REGISTRY_PATH = rf"Software\Microsoft\Office\PowerPoint\Addins\{ADDIN_NAME}"
SOURCE_PPAM = Path(__file__).parent / "AutoAnimate.ppam"
INSTALL_DIR = Path.home() / "AppData" / "Roaming" / "Microsoft" / "AddIns"


def install():
    if not SOURCE_PPAM.exists():
        print(f"Error: {SOURCE_PPAM} not found.")
        print("Run 'python build_addin.py' first to create the .ppam file.")
        sys.exit(1)

    INSTALL_DIR.mkdir(parents=True, exist_ok=True)
    dest = INSTALL_DIR / "AutoAnimate.ppam"
    shutil.copy2(SOURCE_PPAM, dest)
    print(f"Copied to: {dest}")

    key = winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, REGISTRY_PATH)
    winreg.SetValueEx(key, "AutoLoad", 0, winreg.REG_DWORD, 1)
    winreg.SetValueEx(key, "Description", 0, winreg.REG_SZ,
                      "AutoAnimate - Automatic PowerPoint Animations")
    winreg.SetValueEx(key, "FriendlyName", 0, winreg.REG_SZ, "AutoAnimate")
    winreg.SetValueEx(key, "Path", 0, winreg.REG_SZ, str(dest))
    winreg.CloseKey(key)
    print(f"Registry key created: HKCU\\{REGISTRY_PATH}")

    print()
    print("Installation complete.")
    print("Restart PowerPoint to see the AutoAnimate tab in the ribbon.")


def uninstall():
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REGISTRY_PATH)
        print(f"Registry key removed: HKCU\\{REGISTRY_PATH}")
    except FileNotFoundError:
        print("Registry key not found (already uninstalled).")

    dest = INSTALL_DIR / "AutoAnimate.ppam"
    if dest.exists():
        dest.unlink()
        print(f"Removed: {dest}")
    else:
        print(f"File not found: {dest} (already removed)")

    print()
    print("Uninstall complete. Restart PowerPoint.")


def status():
    try:
        key = winreg.OpenKeyEx(winreg.HKEY_CURRENT_USER, REGISTRY_PATH)
        path, _ = winreg.QueryValueEx(key, "Path")
        auto, _ = winreg.QueryValueEx(key, "AutoLoad")
        winreg.CloseKey(key)
        print(f"Status: INSTALLED")
        print(f"  Path: {path}")
        print(f"  AutoLoad: {'Yes' if auto else 'No'}")
        print(f"  File exists: {Path(path).exists()}")
    except FileNotFoundError:
        print("Status: NOT INSTALLED")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python install.py [install|uninstall|status]")
        sys.exit(1)

    cmd = sys.argv[1].lower()
    if cmd == "install":
        install()
    elif cmd == "uninstall":
        uninstall()
    elif cmd == "status":
        status()
    else:
        print(f"Unknown command: {cmd}")
        print("Usage: python install.py [install|uninstall|status]")
        sys.exit(1)
