"""Locate bundled resources both from source and inside a PyInstaller bundle."""

from __future__ import annotations

import sys
from pathlib import Path


def resource_path(name: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        p = Path(base) / "temoprix" / "resources" / name
        if p.exists():
            return p
    return Path(__file__).resolve().parents[1] / "resources" / name
