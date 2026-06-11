# Projectafspraken Voor Codex

## Taal En Stijl

Werk in het Nederlands tenzij de gebruiker anders vraagt.

## Python Installaties

Gebruik voor alle Python-componenten `uv` binnen een virtuele omgeving.

Standaard:

```text
uv venv .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
```

Gebruik geen losse `pip install` buiten `.venv`.

Alle Python tooling die nodig is voor dit project hoort in deze `.venv`.
Gebruik geen virtuele omgevingen of geïnstalleerde tools uit `../Tools`.

## CLI Richtlijn

Volg de contract-first CLI-guidelines uit `../Tools`:

- Python 3.11 of nieuwer;
- Typer voor CLI parsing;
- PyYAML met `safe_load()`;
- Pydantic met `model_validate()`;
- JSON stdout;
- stderr alleen voor diagnostiek;
- voorspelbare exit codes;
- dependencies in `pyproject.toml`;
- minimaal unit tests, CLI-tests en contracttests.

Gebruik `../Tools` alleen als guideline-referentie. Hergebruik geen converter
tools of andere runtime tooling uit die repo.

## Prompt Compiler Richting

Behandel prompts zoals software:

```text
source prompt
  -> compile
  -> runtime artifact
  -> execute
```

Bronnen:

- `agents/*.md`;
- `configs/*.yaml`;
- `schemas/*.schema.json`.

Runtime artifacts:

- `compiled/*.mdc`.

Gebruik voor de CLI primair het commando `promptc`.
