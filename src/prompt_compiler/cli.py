from __future__ import annotations

import json
from typing import Annotated

import typer

from prompt_compiler import __version__

app = typer.Typer(no_args_is_help=True)


@app.command(name="compile")
def compile_command(
    agent_path: Annotated[str, typer.Option("--agent", help="Path to the source prompt markdown.")],
    config_path: Annotated[str, typer.Option("--config", help="Path to the prompt config YAML.")],
    schema_path: Annotated[str, typer.Option("--schema", help="Path to the runtime output schema.")],
    output_path: Annotated[str, typer.Option("--output", help="Path for the compiled .mdc artifact.")],
    optimize: Annotated[
        bool,
        typer.Option("--optimize", help="Normalize and optimize rendered prompt output."),
    ] = False,
    inspect: Annotated[bool, typer.Option("--inspect", help="Include inspection metadata in JSON stdout.")] = False,
    dryrun: Annotated[
        bool,
        typer.Option("--dry-run", "--dryrun", help="Validate and render without writing the .mdc artifact."),
    ] = False,
) -> None:
    """Placeholder command for the first contract-first implementation pass."""
    result = {
        "status": "error",
        "tool_name": "prompt-compiler",
        "tool_version": __version__,
        "input_path": agent_path,
        "output_path": output_path,
        "warnings": [],
        "metadata": {
            "config_path": config_path,
            "dryrun": dryrun,
            "inspect": inspect,
            "optimize": optimize,
            "schema_path": schema_path,
        },
        "error": {
            "code": "not_implemented",
            "message": "The compile command is outlined but not implemented yet.",
        },
    }
    typer.echo(json.dumps(result, sort_keys=True))
    raise typer.Exit(1)


def main() -> None:
    app()
