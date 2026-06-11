# Prompt Compiler Outline

Status: draft

## Doel

`prompt-compiler` is een lokale CLI-tool die promptbronnen compileert naar een
voorspelbaar `.mdc` runtime-artifact voor agent- en orchestration-workflows.

De tool moet klein, testbaar en contract-first blijven. Consumer repos mogen de
tool aanroepen en versies pinnen, maar de echte CLI-contracten en toolmetadata
horen bij de tool zelf.

Tijdens ontwikkeling is `../Tools` alleen guideline-referentie. `promptc`
hergebruikt geen convertertools of andere runtime tooling uit die repo.

Bij oplevering wordt `prompt-compiler` zelf in de Tools repo ondergebracht en
worden contracten, schema's, runbook en registry-entry daar rechtgetrokken.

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

- `promptc compile --input <prompt.md.j2> --config <config.yaml> --schema <schema.json> --output <artifact.mdc>`
- `promptc compile --input <prompt.md.j2> --config <config.yaml> --schema <schema.json> --output <artifact.mdc> --optimize`
- `promptc compile --input <prompt.md.j2> --config <config.yaml> --schema <schema.json> --output <artifact.mdc> --inspect`
- `promptc compile --input <prompt.md.j2> --config <config.yaml> --schema <schema.json> --output <artifact.mdc> --dryrun`
- `promptc compile-all`
- `promptc validate --input <prompt.md> --config <config.yaml> --schema <schema.json>`
- `promptc contract --format json`

`compile` is het hoofdcommando. `--optimize`, `--inspect` en `--dry-run`
alias `--dryrun` zijn command-uitbreidingen op die compile-flow.

## Inputmodel

De bronbestanden beschrijven minimaal:

- `agents/*.md` of `agents/*.md.j2`: source prompt of Jinja2-template per agent;
- `configs/*.yaml`: metadata, variabelen, model/runtime hints en compile-opties;
- `schemas/*.schema.json`: formele outputverwachting voor runtime gebruik;
- `compiled/*.mdc`: gegenereerd en geversioneerd runtime-artifact.

Voor fixtures mag dezelfde informatie ook als sidecars naast de prompt staan:

- `<prompt>.config.yaml`;
- `<prompt>.schema.json`;
- `<prompt>.mdc`.

Input- en outputschema's worden door de client geleverd, niet door `promptc`.
Schema-generatie uit prompttekst is geen interne `promptc`-functie. Als daar
Codex voor nodig is, kan de client de aparte compileerbare prompt
`agents/prompt-generate-schema.md` gebruiken.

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

## Waarde Van `.mdc`

Gewone Markdown is bronmateriaal voor mensen. `.mdc` is het runtime-artifact.

`.mdc` voegt toe:

- hashes van source, config en schema;
- compiler-versie;
- compilemoment;
- gerenderde Jinja2-output;
- expliciete koppeling met het JSON Schema.

Daarmee is zichtbaar welke promptversie werkelijk is uitgevoerd.

Een `.mdc` kan groter zijn dan de bron-`.md`, omdat frontmatter, hashes,
schema/config-verwijzingen en compiler metadata worden toegevoegd. Dat is
verwacht en geen probleem zolang die extra inhoud runtimecontext biedt.

De inputprompt moet zelf een goede prompt blijven. `promptc` voegt
reproduceerbaarheid en contractkoppeling toe, maar verbetert de promptinhoud
niet automatisch.

Performance kan een secundair voordeel zijn doordat renderen, sidecar-resolutie,
metadata-opbouw en hashberekening naar compile time verschuiven. Dit is geen
harde claim zonder benchmark.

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

De teststrategie heeft twee lagen:

- unit tests voor pure compileerfuncties, modelvalidatie, rendering en hashing;
- systeemtests voor de CLI-flow met echte fixturebestanden.

Systeemtests gebruiken meerdere Markdown fixtures:

- plain Markdown prompt;
- Jinja2 Markdown prompt met variabelen;
- gestructureerde multi-section Markdown prompt;
- invalid Markdown/config/schema combinaties zodra validatie bestaat.

Contractvalidatie, CLI `--help`, stdout JSON, stderr diagnostics en fixture-runs
vallen onder de systeemtests. Er komt geen aparte derde testlaag.

## Afhankelijkheden

Alle runtime- en development-afhankelijkheden staan in `pyproject.toml` en
worden via `uv` in de eigen `.venv` geïnstalleerd. Externe Tools-repo tooling is
geen onderdeel van de runtime.
