from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import Any

import yaml
from jinja2 import Environment, StrictUndefined, TemplateError
from jsonschema import Draft202012Validator
from pydantic import ValidationError

from prompt_compiler import __version__
from prompt_compiler.models import CompileOptions, CompileResult, PromptConfig


class CompileError(Exception):
    exit_code = 1
    code = "compile_error"


class InputError(CompileError):
    exit_code = 2
    code = "invalid_input"


class MissingSourceError(CompileError):
    exit_code = 3
    code = "missing_prompt_source"


class OutputWriteError(CompileError):
    exit_code = 4
    code = "output_write_failed"


@dataclass(frozen=True)
class CompileRequest:
    input_path: Path
    config_path: Path
    schema_path: Path
    output_path: Path
    options: CompileOptions
    stdin_text: str | None = None


@dataclass(frozen=True)
class CompileArtifact:
    rendered_prompt: str
    mdc_content: str
    metadata: dict[str, Any]
    warnings: list[str]


def compile_prompt(request: CompileRequest) -> CompileArtifact:
    input_text = request.stdin_text if request.stdin_text is not None else _read_text(request.input_path)
    config_text = _read_text(request.config_path)
    schema_text = _read_text(request.schema_path)

    config = _load_config(config_text, request.config_path)
    schema = _load_schema(schema_text, request.schema_path)
    Draft202012Validator.check_schema(schema)

    rendered = _render_prompt(input_text, config)
    if request.options.optimize:
        rendered = _optimize_prompt(rendered)

    metadata = {
        "input_path": str(request.input_path),
        "config_path": str(request.config_path),
        "schema_path": str(request.schema_path),
        "source_hash": _hash_text(input_text),
        "config_hash": _hash_text(config_text),
        "schema_hash": _hash_text(schema_text),
        "compiler_version": __version__,
        "compiled_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "dryrun": request.options.dryrun,
        "inspect": request.options.inspect,
        "optimize": request.options.optimize,
        "prompt_name": config.name,
        "prompt_version": config.version,
    }
    if request.options.inspect:
        metadata["inspection"] = {
            "rendered_characters": len(rendered),
            "rendered_lines": len(rendered.splitlines()),
            "template_variables": sorted(config.variables),
        }

    return CompileArtifact(
        rendered_prompt=rendered,
        mdc_content=_build_mdc(metadata, rendered),
        metadata=metadata,
        warnings=[],
    )


def write_artifact(path: Path, content: str) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    except OSError as exc:
        raise OutputWriteError(str(exc)) from exc


def build_success_result(request: CompileRequest, artifact: CompileArtifact) -> CompileResult:
    return CompileResult(
        status="ok",
        tool_version=__version__,
        input_path=str(request.input_path),
        output_path=str(request.output_path),
        warnings=artifact.warnings,
        metadata=artifact.metadata,
    )


def build_error_result(
    *,
    input_path: Path,
    output_path: Path,
    code: str,
    message: str,
) -> CompileResult:
    return CompileResult(
        status="error",
        tool_version=__version__,
        input_path=str(input_path),
        output_path=str(output_path),
        error={"code": code, "message": message},
    )


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise MissingSourceError(f"Missing source file: {path}") from exc
    except OSError as exc:
        raise InputError(f"Cannot read source file {path}: {exc}") from exc


def _load_config(config_text: str, path: Path) -> PromptConfig:
    try:
        raw = yaml.safe_load(config_text)
    except yaml.YAMLError as exc:
        raise InputError(f"Invalid YAML config {path}: {exc}") from exc
    try:
        return PromptConfig.model_validate(raw)
    except ValidationError as exc:
        raise InputError(f"Invalid prompt config {path}: {exc}") from exc


def _load_schema(schema_text: str, path: Path) -> dict[str, Any]:
    try:
        raw = json.loads(schema_text)
    except json.JSONDecodeError as exc:
        raise InputError(f"Invalid JSON schema {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise InputError(f"Invalid JSON schema {path}: root must be an object")
    return raw


def _render_prompt(template_text: str, config: PromptConfig) -> str:
    env = Environment(undefined=StrictUndefined, autoescape=False)
    try:
        rendered = env.from_string(template_text).render(**config.template_context())
    except TemplateError as exc:
        raise InputError(f"Prompt template render failed: {exc}") from exc
    return rendered.strip() + "\n"


def _optimize_prompt(prompt: str) -> str:
    lines = [line.rstrip() for line in prompt.splitlines()]
    optimized: list[str] = []
    previous_blank = False
    for line in lines:
        blank = line == ""
        if blank and previous_blank:
            continue
        optimized.append(line)
        previous_blank = blank
    return "\n".join(optimized).strip() + "\n"


def _build_mdc(metadata: dict[str, Any], rendered_prompt: str) -> str:
    frontmatter = yaml.safe_dump(metadata, sort_keys=True, allow_unicode=False).strip()
    return f"---\n{frontmatter}\n---\n\n{rendered_prompt}"


def _hash_text(text: str) -> str:
    return sha256(text.encode("utf-8")).hexdigest()
