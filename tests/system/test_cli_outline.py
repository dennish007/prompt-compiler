from typer.testing import CliRunner

from prompt_compiler.cli import app


def test_help_includes_compile_command() -> None:
    result = CliRunner().invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "compile" in result.stdout


def test_compile_help_includes_extension_flags() -> None:
    result = CliRunner().invoke(app, ["compile", "--help"])

    assert result.exit_code == 0
    assert "--input" in result.stdout
    assert "--agent" not in result.stdout
    assert "--optimize" in result.stdout
    assert "--inspect" in result.stdout
    assert "--dryrun" in result.stdout
    assert "--verbose" in result.stdout
    assert "-v" in result.stdout
