"""Resolve the repository root for source runs and PyInstaller bundles."""

from __future__ import annotations

import sys
from pathlib import Path


def project_root() -> Path:
    """Return the repo root in source layout, or the PyInstaller extract root."""
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent


def ensure_repo_on_path() -> Path:
    """Put the repository root on ``sys.path`` and return it."""
    root = project_root()
    root_str = str(root)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)
    return root
