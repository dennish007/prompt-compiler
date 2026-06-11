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
- unit tests en systeemtests.

Gebruik `../Tools` tijdens ontwikkeling alleen als guideline-referentie.
Hergebruik geen convertertools of andere runtime tooling uit die repo.

Bij oplevering wordt deze compiler zelf in de Tools repo ondergebracht. Trek dan
contracten, schema's, runbook en registry-entry recht volgens de Tools-guidelines.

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

Een `.mdc` artifact mag groter zijn dan de bronprompt, omdat metadata, hashes en
schema/config-verwijzingen worden toegevoegd. Beschouw de `.md` of `.md.j2`
input nog steeds als inhoudelijk goede prompt; `promptc` vervangt geen
promptreview.

## Prompt Sidecars

Voor prompt fixtures en agentprompts mag `promptc` sidecarbestanden naast de
prompt afleiden:

```text
prompt-fa-agent.md
prompt-fa-agent.config.yaml
prompt-fa-agent.schema.json
prompt-fa-agent.mdc
```

Bij wijzigingen aan een prompt moet de bijbehorende `.mdc` opnieuw met
`promptc compile --input <prompt.md>` worden gegenereerd en mee worden
gecommit. Systeemtests moeten bewijzen dat de compile-output wijzigt wanneer de
bronprompt wijzigt.

Schema-inhoud hoort bij de client. `promptc` maakt geen input- of
outputschema's; het gebruikt een expliciete outputschema-sidecar.

Als semantische schema-afleiding uit prompttekst nodig is, gebeurt dat buiten
`promptc`, bijvoorbeeld via Codex. `promptc` beheert daarvoor alleen de
compileerbare prompt `agents/prompt-generate-schema.md` en het bijbehorende
`.mdc` artifact.

## Testafspraak

Beperk tests tot twee lagen:

- unit tests voor pure functies en modelgedrag;
- systeemtests voor CLI-flow en fixture-runs.

Gebruik meerdere Markdown fixtures onder `tests/fixtures/markdown/` naast de
unit tests. Maak geen aparte derde testlaag voor contracttests of CLI-tests;
neem dat gedrag mee in systeemtests.
