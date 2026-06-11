# Prompt Compiler Outline

Status: draft

## Doel

`prompt-compiler` is een lokale CLI-tool die promptbronnen compileert naar een
voorspelbaar `.mdc` runtime-artifact voor agent- en orchestration-workflows.

De tool moet klein, testbaar en contract-first blijven. Consumer repos mogen de
tool aanroepen en versies pinnen, maar de echte CLI-contracten en toolmetadata
horen bij de tool zelf.

## Kernworkflow

```text
YAML CLI contract
   -> PyYAML safe_load()
   -> Pydantic model_validate()
   -> promptbronnen laden
   -> input valideren
   -> Jinja2 template renderen
   -> .mdc outputbestand schrijven
   -> JSON stdout / stderr diagnostics / exit code
```

## Eerste Commands

- `promptc compile --agent <agent.md.j2> --config <config.yaml> --schema <schema.json> --output <artifact.mdc>`
- `promptc compile-all`
- `promptc validate --agent <agent.md> --config <config.yaml> --schema <schema.json>`
- `promptc contract --format json`

## Inputmodel

De bronbestanden beschrijven minimaal:

- `agents/*.md` of `agents/*.md.j2`: source prompt of Jinja2-template per agent;
- `configs/*.yaml`: metadata, variabelen, model/runtime hints en compile-opties;
- `schemas/*.schema.json`: formele outputverwachting voor runtime gebruik;
- `compiled/*.mdc`: gegenereerd en geversioneerd runtime-artifact.

## Outputmodel

stdout bevat JSON met minimaal:

- `status`;
- `tool_name`;
- `tool_version`;
- `input_path`;
- `output_path`;
- `warnings`;
- `metadata`;
- `error`, alleen bij failure.

De promptinhoud zelf gaat naar het `.mdc` outputbestand, niet naar stdout.

## Exit Codes

- `0`: success;
- `1`: verwachte runtimefout;
- `2`: invalid input, CLI usage error of contract violation;
- `3`: ontbrekende promptbron;
- `4`: output write failed.

## Modules

- `cli.py`: Typer entrypoint en command parsing;
- `contract.py`: laden en valideren van het CLI-contract;
- `models.py`: Pydantic modellen voor agentconfig, output en contract;
- `compiler.py`: pure compileer- en renderlogica;
- `io.py`: bestandspaden, lezen en schrijven;
- `result.py`: JSON-resultaatmodellen en exit-code mapping.

## Tests

Minimaal:

- CLI `--help` test;
- contractvalidatie-test;
- succesvolle fixture-run;
- invalid input failure test;
- check dat stdout geldige JSON is;
- check dat stderr geen secrets of grote payloads bevat;
- unit tests voor pure compileerfuncties.

## Registry Voorstel

Als deze tool naar `../Tools` verhuist of daar geregistreerd wordt, voeg dan een
entry toe aan `../Tools/registry/tools.yaml` met:

- `id: prompt-compiler`;
- `tool_type: utility`;
- `implementation_path`;
- `runbook_path`;
- `cli_contract_path`;
- input- en outputschema's;
- command `promptc`;
- runtime Python 3.11, Typer, Pydantic, PyYAML, Jinja2 en jsonschema;
- expliciet netwerk- en secretsbeleid.
