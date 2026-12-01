"""Run provenance: software versions, platform, seeds."""
from __future__ import annotations
import importlib, platform, sys


def environment() -> dict:
    out = {"python": sys.version.split()[0], "platform": platform.platform(), "machine": platform.machine()}
    for m in ("numpy", "scipy", "pandas", "pyarrow", "brian2", "flyalign"):
        try:
            out[m] = importlib.import_module(m).__version__
        except Exception:
            out[m] = None
    return out
