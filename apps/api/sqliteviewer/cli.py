from __future__ import annotations

import threading
import time
import webbrowser
from pathlib import Path

import typer
import uvicorn

from sqliteviewer.api.app import create_app
from sqliteviewer.registry import build_database_registry
from sqliteviewer.serving import create_serving_app
from sqliteviewer.static_assets import BUILD_WEB_ASSETS_HINT, get_static_dir, has_web_ui

app_cli = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    invoke_without_command=True,
    context_settings={"help_option_names": ["-h", "--help"]},
)


def _schedule_browser_open(url: str) -> None:
    def _open() -> None:
        time.sleep(0.5)
        webbrowser.open(url)

    threading.Thread(target=_open, daemon=True).start()


@app_cli.callback()
def serve(
    db_paths: list[Path] = typer.Option(
        ...,
        "--db-path",
        help="Path to SQLite database file (repeatable)",
    ),
    host: str = typer.Option("127.0.0.1", "--host", help="Bind host"),
    port: int = typer.Option(8000, "--port", help="Bind port"),
    api_only: bool = typer.Option(
        False,
        "--api-only",
        help="Serve API only at / (for frontend dev with npm run dev)",
    ),
    open_browser: bool = typer.Option(
        False,
        "--open",
        help="Open browser when the web UI is available",
    ),
    read_only: bool = typer.Option(
        False,
        "--read-only",
        help="Disable SQL write operations (INSERT, UPDATE, DELETE, DDL)",
    ),
) -> None:
    """SQLite schema viewer with SQL inspector."""
    if not db_paths:
        typer.echo("Error: at least one --db-path is required", err=True)
        raise typer.Exit(code=1)

    resolved_paths: list[Path] = []
    for db_path in db_paths:
        resolved = db_path.expanduser().resolve()
        if not resolved.is_file():
            typer.echo(f"Error: database file not found: {resolved}", err=True)
            raise typer.Exit(code=1)
        resolved_paths.append(resolved)

    registry = build_database_registry(resolved_paths)
    static_dir = get_static_dir()
    ui_available = has_web_ui(static_dir)
    base_url = f"http://{host}:{port}"

    if api_only:
        application = create_app(registry, readonly=read_only)
        typer.echo(f"API listening on {base_url}/")
    elif ui_available:
        application = create_serving_app(
            registry, static_dir=static_dir, readonly=read_only
        )
        typer.echo(f"sqliteviewer running at {base_url}/")
        typer.echo(f"API available at {base_url}/api/")
    else:
        typer.echo(f"Warning: {BUILD_WEB_ASSETS_HINT}", err=True)
        typer.echo("Starting in API-only mode.", err=True)
        application = create_app(registry, readonly=read_only)
        typer.echo(f"API listening at {base_url}/")

    if open_browser and not api_only and ui_available:
        _schedule_browser_open(f"{base_url}/")

    uvicorn.run(application, host=host, port=port, factory=False)


def main() -> None:
    """Console script entry point."""
    app_cli()


if __name__ == "__main__":
    main()
