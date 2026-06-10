from __future__ import annotations

import importlib.resources
from pathlib import Path

BUILD_WEB_ASSETS_HINT = (
    "Web UI not built. Run ./scripts/build_web_assets.sh from the sqliteviewer repo root."
)


def get_static_dir() -> Path:
    """Return the packaged static web assets directory."""
    return Path(str(importlib.resources.files("sqliteviewer") / "static"))


def has_web_ui(static_dir: Path | None = None) -> bool:
    """True when index.html is present in the static bundle."""
    directory = static_dir if static_dir is not None else get_static_dir()
    return (directory / "index.html").is_file()
