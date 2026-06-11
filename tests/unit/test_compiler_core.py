from pathlib import Path

import pytest

from prompt_compiler.compiler import CompileRequest, InputError, compile_prompt
from prompt_compiler.models import CompileOptions


FIXTURES = Path(__file__).parents[1] / "fixtures" / "markdown"


def test_compile_plain_markdown_fixture() -> None:
    fixture = FIXTURES / "basic_agent"
    artifact = compile_prompt(
        CompileRequest(
            agent_path=fixture / "agent.md",
            config_path=fixture / "config.yaml",
            schema_path=fixture / "schema.schema.json",
            output_path=Path("compiled/basic_agent.mdc"),
            options=CompileOptions(),
        )
    )

    assert "# Basic Agent" in artifact.rendered_prompt
    assert "source_hash:" in artifact.mdc_content
    assert "compiled_at:" in artifact.mdc_content


def test_compile_jinja_fixture_renders_defaults() -> None:
    fixture = FIXTURES / "jinja_agent"
    artifact = compile_prompt(
        CompileRequest(
            agent_path=fixture / "agent.md.j2",
            config_path=fixture / "config.yaml",
            schema_path=fixture / "schema.schema.json",
            output_path=Path("compiled/risk_agent.mdc"),
            options=CompileOptions(inspect=True),
        )
    )

    assert "You assess trading risk." in artifact.rendered_prompt
    assert "- low" in artifact.rendered_prompt
    assert artifact.metadata["inspection"]["template_variables"] == ["domain", "severity_levels"]


def test_missing_jinja_variable_fails() -> None:
    with pytest.raises(InputError, match="undefined_required"):
        compile_prompt(
            CompileRequest(
                agent_path=FIXTURES / "invalid_agent" / "agent.md.j2",
                config_path=FIXTURES / "invalid_agent" / "config.yaml",
                schema_path=FIXTURES / "invalid_agent" / "schema.schema.json",
                output_path=Path("compiled/invalid_agent.mdc"),
                options=CompileOptions(),
            )
        )
