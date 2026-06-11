from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated

import typer

from prompt_compiler.compiler import (
    CompileError,
    CompileRequest,
    InputError,
    build_error_result,
    build_success_result,
    compile_prompt,
    write_artifact,
)
from prompt_compiler.models import CompileOptions

app = typer.Typer(no_args_is_help=True)


@app.command(name="compile")
def compile_command(
    input_path: Annotated[str, typer.Option("--input", help="Path to the source prompt markdown, or '-' for stdin.")],
    config_path: Annotated[
        str | None,
        typer.Option("--config", help="Path to the prompt config YAML. Defaults to <input>.config.yaml."),
    ] = None,
    schema_path: Annotated[
        str | None,
        typer.Option("--schema", help="Path to the runtime output schema. Defaults to <input>.schema.json."),
    ] = None,
    output_path: Annotated[
        str | None,
        typer.Option("--output", help="Path for the compiled .mdc artifact. Defaults to <input>.mdc."),
    ] = None,
    optimize: Annotated[
        bool,
        typer.Option("--optimize", help="Normalize and optimize rendered prompt output."),
    ] = False,
    inspect: Annotated[bool, typer.Option("--inspect", help="Include inspection metadata in JSON stdout.")] = False,
    dryrun: Annotated[
        bool,
        typer.Option("--dry-run", "--dryrun", help="Validate and render without writing the .mdc artifact."),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", "-v", help="Write resolved paths and diagnostics to stderr."),
    ] = False,
) -> None:
    """Compile a Markdown or Jinja2 Markdown prompt into an .mdc artifact."""
    try:
        request = _build_request(
            input_path=input_path,
            config_path=config_path,
            schema_path=schema_path,
            output_path=output_path,
            options=CompileOptions(optimize=optimize, inspect=inspect, dryrun=dryrun),
        )
    except CompileError as exc:
        _echo_error(str(exc))
        result = build_error_result(
            input_path=Path(input_path),
            output_path=Path(output_path or ""),
            code=exc.code,
            message=str(exc),
        )
        _echo_json(result.model_dump(exclude_none=True))
        raise typer.Exit(exc.exit_code) from exc
    if verbose:
        _echo_verbose(request)
        if request.stdin_text is not None:
            _echo_error("reading prompt source from stdin")
        if dryrun:
            _echo_error("dry run enabled: .mdc artifact will not be written")
    try:
        artifact = compile_prompt(request)
        if not dryrun:
            write_artifact(request.output_path, artifact.mdc_content)
        _echo_json(build_success_result(request, artifact).model_dump(exclude_none=True))
    except CompileError as exc:
        _echo_error(str(exc))
        result = build_error_result(
            input_path=request.input_path,
            output_path=request.output_path,
            code=exc.code,
            message=str(exc),
        )
        _echo_json(result.model_dump(exclude_none=True))
        raise typer.Exit(exc.exit_code) from exc


@app.command()
def validate(
    input_path: Annotated[str, typer.Option("--input", help="Path to the source prompt markdown, or '-' for stdin.")],
    config_path: Annotated[
        str | None,
        typer.Option("--config", help="Path to the prompt config YAML. Defaults to <input>.config.yaml."),
    ] = None,
    schema_path: Annotated[
        str | None,
        typer.Option("--schema", help="Path to the runtime output schema. Defaults to <input>.schema.json."),
    ] = None,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", "-v", help="Write resolved paths and diagnostics to stderr."),
    ] = False,
) -> None:
    """Validate prompt sources without writing an artifact."""
    try:
        request = _build_request(
            input_path=input_path,
            config_path=config_path,
            schema_path=schema_path,
            output_path="",
            options=CompileOptions(dryrun=True),
        )
    except CompileError as exc:
        _echo_error(str(exc))
        result = build_error_result(
            input_path=Path(input_path),
            output_path=Path(""),
            code=exc.code,
            message=str(exc),
        )
        _echo_json(result.model_dump(exclude_none=True))
        raise typer.Exit(exc.exit_code) from exc
    if verbose:
        _echo_verbose(request)
        if request.stdin_text is not None:
            _echo_error("reading prompt source from stdin")
    try:
        artifact = compile_prompt(request)
        _echo_json(build_success_result(request, artifact).model_dump(exclude_none=True))
    except CompileError as exc:
        _echo_error(str(exc))
        result = build_error_result(
            input_path=request.input_path,
            output_path=request.output_path,
            code=exc.code,
            message=str(exc),
        )
        _echo_json(result.model_dump(exclude_none=True))
        raise typer.Exit(exc.exit_code) from exc


def _build_request(
    *,
    input_path: str,
    config_path: str | None,
    schema_path: str | None,
    output_path: str | None,
    options: CompileOptions,
) -> CompileRequest:
    if input_path == "-":
        if config_path is None or schema_path is None:
            raise InputError("--input - requires explicit --config and --schema")
        if output_path is None and not options.dryrun:
            raise InputError("--input - requires explicit --output unless --dryrun is used")
        return CompileRequest(
            input_path=Path("-"),
            config_path=Path(config_path),
            schema_path=Path(schema_path),
            output_path=Path(output_path or ""),
            options=options,
            stdin_text=sys.stdin.read(),
        )

    source = Path(input_path)
    return CompileRequest(
        input_path=source,
        config_path=Path(config_path) if config_path is not None else _sidecar_path(source, ".config.yaml"),
        schema_path=Path(schema_path) if schema_path is not None else _sidecar_path(source, ".schema.json"),
        output_path=Path(output_path) if output_path is not None else _sidecar_path(source, ".mdc"),
        options=options,
    )


def _echo_json(payload: dict[str, object]) -> None:
    typer.echo(json.dumps(payload, sort_keys=True))


def _echo_error(message: str) -> None:
    typer.echo(message, err=True, file=sys.stderr)


def _echo_verbose(request: CompileRequest) -> None:
    _echo_error(f"input: {request.input_path}")
    _echo_error(f"config: {request.config_path}")
    _echo_error(f"schema: {request.schema_path}")
    _echo_error(f"output: {request.output_path}")


def _sidecar_path(input_path: Path, suffix: str) -> Path:
    base_name = input_path.name.removesuffix(".md.j2") if input_path.name.endswith(".md.j2") else input_path.stem
    return input_path.with_name(f"{base_name}{suffix}")


def main() -> None:
    app()
