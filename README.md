# Prompt Compiler

Status: eerste werkende opzet

`prompt-compiler` is een contract-first Python CLI voor het samenstellen,
valideren en exporteren van promptbronnen naar herbruikbare `.mdc`
runtime-artifacts.

De projectopzet volgt de CLI-richtlijnen uit `../Tools`:

- Python 3.11 of nieuwer;
- Typer voor de commandline-interface;
- PyYAML met `safe_load()` voor YAML-contracten;
- Pydantic voor typed contract- en inputvalidatie;
- JSON naar stdout voor machineleesbare resultaten;
- stderr alleen voor diagnostiek;
- voorspelbare exit codes;
- dependencies in `pyproject.toml`;
- installs via `uv` binnen `.venv`;
- unit tests en systeemtests.

Tijdens ontwikkeling is `../Tools` alleen een referentie voor de guidelines. Dit
project hergebruikt geen convertertools of andere runtime tooling uit die repo.
Bij oplevering wordt de compiler zelf in de Tools repo ondergebracht.

## Scope

De eerste werkende opzet compileert bronbestanden uit `agents/`, `configs/` en
`schemas/` naar een genormaliseerd `.mdc` artifact in `compiled/`.

Niet in de eerste versie:

- remote registry-publicatie;
- secretsbeheer;
- modeluitvoering;
- automatische evaluatie van promptkwaliteit.

## Projectstructuur

```text
contracts/
  prompt-compiler.v1.yaml
  prompt-compiler.input.schema.json
  prompt-compiler.output.schema.json
agents/
configs/
schemas/
compiled/
docs/
  outline.md
runbook/
  runbook.md
src/
  prompt_compiler/
tests/
  fixtures/markdown/
  system/
  unit/
```

## Command

```text
promptc compile --agent agents/risk_agent.md --config configs/risk_agent.yaml --schema schemas/risk_verdict.schema.json --output compiled/risk_agent.mdc
```

Als prompt-sidecars naast de prompt staan, kan `promptc` paden afleiden:

```text
promptc compile --agent tests/fixtures/markdown/fa_agent/prompt-fa-agent.md
```

Dit gebruikt standaard:

- `prompt-fa-agent.config.yaml`;
- `prompt-fa-agent.schema.json`;
- `prompt-fa-agent.mdc`.

Schema's worden niet semantisch door `promptc` uit prompttekst afgeleid. Als dat
nodig is, kan een externe Codex-stap de compileerbare prompt
`agents/prompt-generate-schema.md` gebruiken.

Command-uitbreidingen:

- `--optimize`: optimaliseer de gerenderde prompt voor runtime;
- `--inspect`: geef extra inspectiemetadata terug in JSON stdout;
- `--dry-run` of `--dryrun`: valideer/render zonder artifact te schrijven.

stdout blijft JSON. De gecompileerde prompt wordt naar een `.mdc` bestand
geschreven.

## Tests

De testset bestaat uit unit tests en systeemtests. Systeemtests gebruiken
meerdere Markdown fixtures onder `tests/fixtures/markdown/`.
