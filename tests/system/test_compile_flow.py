from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator
from typer.testing import CliRunner

from prompt_compiler.cli import app


FIXTURES = Path(__file__).parents[1] / "fixtures" / "markdown"


def test_compile_writes_mdc_artifact(tmp_path: Path) -> None:
    fixture = FIXTURES / "structured_agent"
    output_path = tmp_path / "structured_agent.mdc"

    result = CliRunner().invoke(
        app,
        [
            "compile",
            "--input",
            str(fixture / "agent.md"),
            "--config",
            str(fixture / "config.yaml"),
            "--schema",
            str(fixture / "schema.schema.json"),
            "--output",
            str(output_path),
        ],
    )

    assert result.exit_code == 0
    assert output_path.exists()
    assert "source_hash:" in output_path.read_text(encoding="utf-8")
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["output_path"] == str(output_path)


def test_compile_dryrun_does_not_write_artifact(tmp_path: Path) -> None:
    fixture = FIXTURES / "basic_agent"
    output_path = tmp_path / "basic_agent.mdc"

    result = CliRunner().invoke(
        app,
        [
            "compile",
            "--input",
            str(fixture / "agent.md"),
            "--config",
            str(fixture / "config.yaml"),
            "--schema",
            str(fixture / "schema.schema.json"),
            "--output",
            str(output_path),
            "--dryrun",
            "--inspect",
        ],
    )

    assert result.exit_code == 0
    assert not output_path.exists()
    payload = json.loads(result.stdout)
    assert payload["metadata"]["dryrun"] is True
    assert payload["metadata"]["inspection"]["rendered_lines"] > 0


def test_compile_invalid_template_returns_json_error(tmp_path: Path) -> None:
    fixture = FIXTURES / "invalid_agent"
    output_path = tmp_path / "invalid_agent.mdc"

    result = CliRunner().invoke(
        app,
        [
            "compile",
            "--input",
            str(fixture / "agent.md.j2"),
            "--config",
            str(fixture / "config.yaml"),
            "--schema",
            str(fixture / "schema.schema.json"),
            "--output",
            str(output_path),
        ],
    )

    assert result.exit_code == 2
    assert "undefined_required" in result.stderr
    payload = json.loads(result.stdout)
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "invalid_input"


def test_compile_fa_agent_fixture_preserves_forbidden_behaviour(tmp_path: Path) -> None:
    fixture = FIXTURES / "fa_agent"
    output_path = tmp_path / "fa_agent.mdc"

    result = CliRunner().invoke(
        app,
        [
            "compile",
            "--input",
            str(fixture / "prompt-fa-agent.md"),
            "--output",
            str(output_path),
            "--optimize",
        ],
    )

    assert result.exit_code == 0
    compiled = output_path.read_text(encoding="utf-8")
    assert "# FA Agent" in compiled
    assert "Never provide:" in compiled
    assert "* buy recommendation" in compiled
    assert "Return JSON only." in compiled
    payload = json.loads(result.stdout)
    assert payload["metadata"]["prompt_name"] == "fa_agent"


def test_fa_agent_fixture_validates_input_and_output_schema_sidecars() -> None:
    fixture = FIXTURES / "fa_agent"
    input_schema = json.loads((fixture / "prompt-fa-agent.input.schema.json").read_text(encoding="utf-8"))
    output_schema = json.loads((fixture / "prompt-fa-agent.schema.json").read_text(encoding="utf-8"))

    Draft202012Validator.check_schema(input_schema)
    Draft202012Validator(input_schema).validate({"stock": "AAPL"})

    Draft202012Validator.check_schema(output_schema)
    Draft202012Validator(output_schema).validate(
        {
            "business_quality": {
                "score": "INSUFFICIENT_DATA",
                "summary": "INSUFFICIENT_DATA",
                "evidence": ["INSUFFICIENT_DATA"],
            },
            "financial_quality": {
                "summary": "INSUFFICIENT_DATA",
                "evidence": ["INSUFFICIENT_DATA"],
            },
            "valuation": {
                "rating": "INSUFFICIENT_DATA",
                "evidence": ["INSUFFICIENT_DATA"],
            },
            "growth_outlook": {
                "summary": "INSUFFICIENT_DATA",
                "evidence": ["INSUFFICIENT_DATA"],
            },
            "risk_factors": [
                {
                    "category": "business",
                    "rank": "INSUFFICIENT_DATA",
                    "evidence": ["INSUFFICIENT_DATA"],
                }
            ],
            "confidence_level": "LOW",
        }
    )


def test_compile_defaults_to_agent_sidecars(tmp_path: Path) -> None:
    fixture = FIXTURES / "fa_agent"
    prompt_path = tmp_path / "prompt-fa-agent.md"
    config_path = tmp_path / "prompt-fa-agent.config.yaml"
    schema_path = tmp_path / "prompt-fa-agent.schema.json"
    output_path = tmp_path / "prompt-fa-agent.mdc"

    prompt_path.write_text((fixture / "prompt-fa-agent.md").read_text(encoding="utf-8"), encoding="utf-8")
    config_path.write_text((fixture / "prompt-fa-agent.config.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    schema_path.write_text((fixture / "prompt-fa-agent.schema.json").read_text(encoding="utf-8"), encoding="utf-8")

    first = CliRunner().invoke(app, ["compile", "--input", str(prompt_path)])
    first_output = output_path.read_text(encoding="utf-8")

    prompt_path.write_text(prompt_path.read_text(encoding="utf-8") + "\n\nUpdate marker.\n", encoding="utf-8")
    second = CliRunner().invoke(app, ["compile", "--input", str(prompt_path)])
    second_output = output_path.read_text(encoding="utf-8")

    assert first.exit_code == 0
    assert second.exit_code == 0
    assert "Update marker." in second_output
    assert first_output != second_output


def test_compile_reads_prompt_from_stdin(tmp_path: Path) -> None:
    fixture = FIXTURES / "fa_agent"
    output_path = tmp_path / "stdin-fa-agent.mdc"

    result = CliRunner().invoke(
        app,
        [
            "compile",
            "--input",
            "-",
            "--config",
            str(fixture / "prompt-fa-agent.config.yaml"),
            "--schema",
            str(fixture / "prompt-fa-agent.schema.json"),
            "--output",
            str(output_path),
        ],
        input=(fixture / "prompt-fa-agent.md").read_text(encoding="utf-8"),
    )

    assert result.exit_code == 0
    compiled = output_path.read_text(encoding="utf-8")
    assert "input_path: '-'" in compiled
    assert "# FA Agent" in compiled
    payload = json.loads(result.stdout)
    assert payload["input_path"] == "-"


def test_compile_stdin_requires_explicit_schema_and_config() -> None:
    result = CliRunner().invoke(app, ["compile", "--input", "-", "--dryrun"], input="# Prompt")

    assert result.exit_code == 2
    assert "--input - requires explicit --config and --schema" in result.stderr
    payload = json.loads(result.stdout)
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "invalid_input"


def test_verbose_writes_diagnostics_to_stderr_only(tmp_path: Path) -> None:
    fixture = FIXTURES / "basic_agent"
    output_path = tmp_path / "basic_agent.mdc"

    result = CliRunner().invoke(
        app,
        [
            "compile",
            "--input",
            str(fixture / "agent.md"),
            "--config",
            str(fixture / "config.yaml"),
            "--schema",
            str(fixture / "schema.schema.json"),
            "--output",
            str(output_path),
            "-v",
        ],
    )

    assert result.exit_code == 0
    assert "input:" in result.stderr
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
