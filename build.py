"""
Nuitka Build Script
===================
Builds the Farzetki Downloader as a standalone Windows executable
using Nuitka compiler.

Usage:
    python build.py
    python build.py --onefile
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

APP_NAME = "FarzetkiDownloader"
ENTRY_POINT = "main.py"
OUTPUT_DIR = "dist"


def find_nuitka() -> str:
    """Find Nuitka binary path."""
    nuitka = shutil.which("nuitka")
    if nuitka:
        return nuitka
    # Try python -m nuitka
    return f"{sys.executable} -m nuitka"


def build(onefile: bool = False) -> None:
    """
    Build the application with Nuitka.

    Args:
        onefile: If True, creates a single executable file.
    """
    project_dir = Path(__file__).parent
    os.chdir(project_dir)

    print(f"{'=' * 60}")
    print(f"Building {APP_NAME}")
    print(f"{'=' * 60}")

    cmd = [
        sys.executable, "-m", "nuitka",
        "--standalone",
        f"--output-dir={OUTPUT_DIR}",
        f"--output-filename={APP_NAME}.exe",
        "--enable-plugin=pyside6",
        "--windows-console-mode=disable",
        "--include-package=core",
        "--include-package=ui",
        "--include-package=app",
        "--include-package=config",
        "--include-package=database",
        "--include-package=viewmodels",
        "--include-package=workers",
        "--include-data-files=config/default_config.json=config/default_config.json",
        "--include-data-files=core/localization/tr.json=core/localization/tr.json",
        "--include-data-files=core/localization/en.json=core/localization/en.json",
        "--assume-yes-for-downloads",
        "--remove-output",
    ]

    if onefile:
        cmd.append("--onefile")

    # App icon (if exists)
    icon_path = project_dir / "assets" / "icons" / "app.ico"
    if icon_path.exists():
        cmd.append(f"--windows-icon-from-ico={icon_path}")

    # Company info
    cmd.extend([
        f"--windows-product-name={APP_NAME}",
        "--windows-company-name=Farzetki",
        "--windows-product-version=1.0.0",
        f"--windows-file-description=Farzetki Video Downloader",
    ])

    cmd.append(ENTRY_POINT)

    print(f"\nCommand: {' '.join(cmd)}\n")

    result = subprocess.run(cmd, cwd=str(project_dir))

    if result.returncode == 0:
        print(f"\n{'=' * 60}")
        print(f"✅ Build successful! Output: {OUTPUT_DIR}/")
        print(f"{'=' * 60}")
    else:
        print(f"\n{'=' * 60}")
        print(f"❌ Build failed with exit code {result.returncode}")
        print(f"{'=' * 60}")
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=f"Build {APP_NAME}")
    parser.add_argument(
        "--onefile",
        action="store_true",
        help="Create a single executable file",
    )
    args = parser.parse_args()
    build(onefile=args.onefile)


if __name__ == "__main__":
    main()
