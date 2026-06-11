from typer.testing import CliRunner

from prompt_compiler.cli import app


def test_help_includes_compile_command() -> None:
    result = CliRunner().invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "compile" in result.stdout
