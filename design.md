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

Alle installaties lopen via `uv` binnen `.venv`.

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

## Markdown Conversie

`promptc` converteert zelf geen PDF, DOCX of PPTX naar Markdown.

Upstream preprocessors uit `../Tools` blijven daarvoor verantwoordelijk:

- `PDF2MD`, command `pdf-to-md`: PDF naar Markdown;
- `office-to-markdown`, command `office-to-markdown`: DOCX/PPTX naar Markdown.

Daarna kan `promptc` de geproduceerde Markdown als source prompt gebruiken.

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

## Contractregels

- stdout is machineleesbare JSON;
- promptinhoud wordt naar `.mdc` bestanden geschreven, niet naar stdout;
- stderr bevat alleen diagnostiek;
- secrets worden niet gelogd of naar artifacts geschreven;
- exit codes zijn voorspelbaar en gedocumenteerd.
