#!/usr/bin/env python3
"""Export FastAPI OpenAPI schema to packages/api-types/openapi.json."""

from __future__ import annotations

import json
from pathlib import Path

from sqliteviewer.api.app import create_app

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "packages" / "api-types" / "openapi.json"


def main() -> None:
    app = create_app()
    schema = app.openapi()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
    print(f"OpenAPI schema written to {OUTPUT}")


if __name__ == "__main__":
    main()
