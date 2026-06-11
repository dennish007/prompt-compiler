# Prompt Compiler Runbook

Status: eerste werkende opzet

## Installatie

```text
uv venv .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
```

## Basisgebruik

```text
promptc compile --input agents/risk_agent.md --config configs/risk_agent.yaml --schema schemas/risk_verdict.schema.json --output compiled/risk_agent.mdc
```

Met sidecars naast de prompt:

```text
promptc compile --input tests/fixtures/markdown/fa_agent/prompt-fa-agent.md
```

Voor controle zonder write:

```text
promptc compile --input agents/risk_agent.md --config configs/risk_agent.yaml --schema schemas/risk_verdict.schema.json --output compiled/risk_agent.mdc --dryrun --inspect
```

## Contract

- CLI-contract: `contracts/prompt-compiler.v1.yaml`
- Input schema: `contracts/prompt-compiler.input.schema.json`
- Output schema: `contracts/prompt-compiler.output.schema.json`

## Operationele Afspraken

- stdout is altijd machineleesbare JSON voor compile- en validate-commands.
- stderr bevat alleen diagnostiek.
- stdin is prompt source wanneer `--input -` wordt gebruikt.
- Promptinhoud wordt naar `.mdc` bestanden geschreven, niet naar stdout.
- Secrets worden niet gelezen, gelogd of naar repo-bestanden geschreven.
- De eerste versie gebruikt geen netwerk.
- Installs verlopen altijd via `uv` binnen `.venv`.

## Checks

```text
uv run pytest
uv run ruff check .
uv run pyright
```
