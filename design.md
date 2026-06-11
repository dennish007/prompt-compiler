# Prompt Compiler Design

Status: draft

## Doel

`promptc` compileert promptbronnen naar reproduceerbare `.mdc`
runtime-artifacts. Productieruntime gebruikt geen losse `.md` bronprompts, maar
uitsluitend gecompileerde artifacts uit `compiled/`.

## Bronnen En Artifacts

Source of truth:

- `agents/*.md` of `agents/*.md.j2`: agentprompt of Jinja2-template;
- `configs/*.yaml`: promptmetadata, variabelen en runtime hints;
- `schemas/*.schema.json`: formele outputverwachting.

Generated artifact:

- `compiled/*.mdc`: gecompileerd, geversioneerd runtime-artifact.

Voor fixtures en compacte agentmappen ondersteunt `promptc` ook sidecars naast
de prompt:

- `<prompt>.config.yaml`;
- `<prompt>.schema.json`;
- `<prompt>.mdc`.

## Compile Flow

```text
agents/<name>.md(.j2)
      +
configs/<name>.yaml
      +
schemas/<schema>.schema.json
      |
      v
promptc compile
      |
      v
Jinja2 render
      |
      v
compiled/<name>.mdc
```

## Python Tooling

Runtime:

- `Typer`: CLI commands en argument parsing;
- `PyYAML`: YAML laden met `safe_load()`;
- `Pydantic`: contract-, config- en outputvalidatie;
- `Jinja2`: prompttemplates renderen;
- `jsonschema`: JSON Schema validatie.

Development:

- `uv`: `.venv`, installaties, lockfile en checks;
- `pytest`: tests;
- `ruff`: linting;
- `pyright`: typecheck.

Alle Python tooling wordt in de project-`.venv` geïnstalleerd via `uv`. De tool
leunt niet op Python packages, CLIs of virtuele omgevingen uit `../Tools`.

## Jinja2 Rol

Jinja2 is de renderlaag, niet de contractlaag.

De config levert variabelen aan de template. Pydantic valideert eerst de config,
daarna rendert Jinja2 de prompt. De compiler gebruikt strict variable handling:
ontbrekende variabelen moeten falen voordat een `.mdc` artifact wordt
geschreven.

Voorbeeld:

```text
agents/risk_agent.md.j2
configs/risk_agent.yaml
schemas/risk_verdict.schema.json
compiled/risk_agent.mdc
```

## Scopegrens

Tijdens ontwikkeling is `../Tools` alleen een referentie voor de
contract-first CLI-guidelines.

`promptc` hergebruikt geen andere tooling uit `../Tools`, ook geen
convertertools. Er is dus geen runtime-afhankelijkheid op externe CLI-tools uit
de Tools repo.

De eerste versie ondersteunt alleen promptbronnen die al als Markdown of
Jinja2-Markdown-template in deze repo staan. Dit houdt de afhankelijkheden klein
en de compiler reproduceerbaar binnen de eigen `.venv`.

## Oplevering Naar Tools Repo

Bij oplevering wordt `prompt-compiler` zelf onderdeel van de Tools repo. Dan
worden de implementatie, CLI-contracten, schema's, runbook en registry-entry
daar rechtgetrokken volgens de geldende Tools-guidelines.

Ook na die oplevering blijft de dependency-scope minimaal: de compiler gebruikt
zijn eigen Python dependencies en krijgt geen runtime-afhankelijkheid op andere
Tools-repo CLI's.

## MDC Inhoud

Een `.mdc` artifact bevat minimaal:

- gerenderde prompttekst;
- verwijzing naar source agent/config/schema;
- `source_hash`;
- `config_hash`;
- `schema_hash`;
- `compiler_version`;
- `compiled_at`.

## Commands

Eerste commandset:

- `promptc compile --agent <agent.md.j2> --config <config.yaml> --schema <schema.json> --output <artifact.mdc>`;
- `promptc validate --agent <agent.md.j2> --config <config.yaml> --schema <schema.json>`;
- `promptc compile-all`;
- `promptc compile-all --check`;
- `promptc contract --format json`.

Wanneer `--config`, `--schema` of `--output` ontbreken, leidt `promptc` deze af
van het agentpad. Voor `prompt-fa-agent.md` worden dat:

- `prompt-fa-agent.config.yaml`;
- `prompt-fa-agent.schema.json`;
- `prompt-fa-agent.mdc`.

## Schema Generatie

`promptc` doet geen semantische schema-afleiding uit prompttekst. Wanneer een
schema uit een prompt moet worden ontworpen, gebeurt dat buiten `promptc`,
bijvoorbeeld met Codex.

Voor die externe stap beheert deze repo wel een compileerbare prompt:

- source: `agents/prompt-generate-schema.md`;
- artifact: `agents/prompt-generate-schema.mdc`.

De uitkomst van die externe schema-generatiestap wordt daarna als
`<prompt>.schema.json` sidecar naast de doelprompt opgeslagen en door `promptc`
gebruikt tijdens compile en validate.

`compile` is het hoofdcommando. Het ondersteunt deze uitbreidingsflags:

- `--optimize`: render en normaliseer de prompt naar een compacte runtimevorm;
- `--inspect`: voeg inspectiemetadata toe aan JSON stdout;
- `--dry-run` en alias `--dryrun`: valideer en render zonder `.mdc` te schrijven.

## Contractregels

- stdout is machineleesbare JSON;
- promptinhoud wordt naar `.mdc` bestanden geschreven, niet naar stdout;
- stderr bevat alleen diagnostiek;
- secrets worden niet gelogd of naar artifacts geschreven;
- exit codes zijn voorspelbaar en gedocumenteerd.

## Teststrategie

De testset blijft beperkt tot twee lagen:

- unit tests voor pure functies, modelvalidatie, rendering en hashing;
- systeemtests voor de CLI-flow met echte fixturebestanden.

Systeemtests gebruiken meerdere Markdown fixtures naast de unit tests:

- plain Markdown prompt;
- Jinja2 Markdown prompt met variabelen;
- gestructureerde multi-section Markdown prompt;
- invalid Markdown/config/schema combinaties zodra validatie bestaat.

Er komt geen aparte contracttest- of CLI-testlaag naast deze twee lagen.
Contract- en CLI-gedrag vallen onder de systeemtests.
