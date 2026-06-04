# -*- coding: utf-8 -*-
from __future__ import annotations

import os
from pathlib import Path


def _add_pywin32_dll_dir() -> None:
    dll_dir = os.environ.get("AUTOTASKSTUDIO_PYWIN32_DLL_DIR")
    if not dll_dir:
        return
    path = Path(dll_dir)
    if not path.exists():
        return
    add_dll_directory = getattr(os, "add_dll_directory", None)
    if add_dll_directory is not None:
        add_dll_directory(str(path))


_add_pywin32_dll_dir()

try:
    import pywin32_bootstrap  # noqa: F401
except Exception:
    pass
