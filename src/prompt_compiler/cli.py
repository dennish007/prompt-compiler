from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated

import typer

from prompt_compiler.compiler import (
    CompileError,
    CompileRequest,
    build_error_result,
    build_success_result,
    compile_prompt,
    write_artifact,
)
from prompt_compiler.models import CompileOptions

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
    """Compile a Markdown or Jinja2 Markdown prompt into an .mdc artifact."""
    request = CompileRequest(
        agent_path=Path(agent_path),
        config_path=Path(config_path),
        schema_path=Path(schema_path),
        output_path=Path(output_path),
        options=CompileOptions(optimize=optimize, inspect=inspect, dryrun=dryrun),
    )
    try:
        artifact = compile_prompt(request)
        if not dryrun:
            write_artifact(request.output_path, artifact.mdc_content)
        _echo_json(build_success_result(request, artifact).model_dump(exclude_none=True))
    except CompileError as exc:
        _echo_error(str(exc))
        result = build_error_result(
            agent_path=request.agent_path,
            output_path=request.output_path,
            code=exc.code,
            message=str(exc),
        )
        _echo_json(result.model_dump(exclude_none=True))
        raise typer.Exit(exc.exit_code) from exc


@app.command()
def validate(
    agent_path: Annotated[str, typer.Option("--agent", help="Path to the source prompt markdown.")],
    config_path: Annotated[str, typer.Option("--config", help="Path to the prompt config YAML.")],
    schema_path: Annotated[str, typer.Option("--schema", help="Path to the runtime output schema.")],
) -> None:
    """Validate prompt sources without writing an artifact."""
    request = CompileRequest(
        agent_path=Path(agent_path),
        config_path=Path(config_path),
        schema_path=Path(schema_path),
        output_path=Path(""),
        options=CompileOptions(dryrun=True),
    )
    try:
        artifact = compile_prompt(request)
        _echo_json(build_success_result(request, artifact).model_dump(exclude_none=True))
    except CompileError as exc:
        _echo_error(str(exc))
        result = build_error_result(
            agent_path=request.agent_path,
            output_path=request.output_path,
            code=exc.code,
            message=str(exc),
        )
        _echo_json(result.model_dump(exclude_none=True))
        raise typer.Exit(exc.exit_code) from exc


def _echo_json(payload: dict[str, object]) -> None:
    typer.echo(json.dumps(payload, sort_keys=True))


def _echo_error(message: str) -> None:
    typer.echo(message, err=True, file=sys.stderr)


def main() -> None:
    app()
