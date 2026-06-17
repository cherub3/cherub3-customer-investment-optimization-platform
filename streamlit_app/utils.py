"""
Deployment-safe path resolution for all Streamlit pages.

REPO_ROOT is resolved from this file's location:
  streamlit_app/utils.py  → parents[1] = repo root
"""
import os
from pathlib import Path

# This file lives at: <repo_root>/streamlit_app/utils.py
# parents[0] = streamlit_app/
# parents[1] = repo root
_HERE = Path(__file__).resolve()
REPO_ROOT = _HERE.parents[1]

PROCESSED = REPO_ROOT / "data" / "processed"
DECISION  = REPO_ROOT / "data" / "decision_outputs"


def get_data_path(*parts: str) -> Path:
    """Return an absolute path under the repo root."""
    return REPO_ROOT.joinpath(*parts)


def debug_paths(st, label: str, path: Path) -> None:
    """Write path-resolution debug info to the Streamlit page."""
    st.caption(
        f"[debug] {label} | cwd={os.getcwd()} | "
        f"resolved={path} | exists={path.exists()}"
    )
