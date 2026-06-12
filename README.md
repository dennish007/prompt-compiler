# Prompt Compiler

Contract-first Python CLI voor het compileren van promptbronnen naar
reproduceerbare `.mdc` runtime-artifacts.

`promptc` behandelt prompts als software: source prompt, config en schema zijn
de bronbestanden; de `.mdc` output is het gegenereerde runtime-artifact dat door
agent- of orchestration-tools gebruikt kan worden.

## Status

Eerste werkende opzet.

Aanwezig:

- Markdown en Jinja2 Markdown prompt compilation;
- sidecar discovery voor config, schema en output;
- `.mdc` output met YAML frontmatter;
- hashes voor source, config en schema;
- compiler version en compile timestamp;
- JSON stdout en diagnostics via stderr;
- unit tests en systeemtests met Markdown fixtures.

Nog niet aanwezig:

- `compile-all`;
- `compile-all --check`;
- schema-generatie binnen `promptc`;
- modeluitvoering;
- remote registry-publicatie.

## Waarom

Prompts worden vaak direct als losse Markdown gebruikt. Dit project maakt daar
een expliciete buildstap van:

```text
source prompt
  + config
  + JSON schema
  -> promptc compile
  -> .mdc runtime artifact
```

Daarmee worden prompt-runs reproduceerbaar, diffbaar en traceerbaar.

## Waarom Compiled Markdown

Gewone Markdown is geschikt als bronbestand: mensen kunnen het lezen, reviewen
en aanpassen. Voor runtimegebruik mist gewone Markdown alleen context: je ziet
niet automatisch met welke config, welk schema of welke compiler-versie de
prompt bedoeld was.

Compiled Markdown (`.mdc`) voegt die runtimecontext toe zonder de prompttekst
onleesbaar te maken.

| Gewone Markdown | Compiled Markdown |
| --- | --- |
| Menselijke source prompt. | Runtime artifact. |
| Geen ingebouwde link met config of schema. | Bevat config- en schema-hashes. |
| Geen compiler-versie of compilemoment. | Bevat `compiler_version` en `compiled_at`. |
| Templatevariabelen kunnen nog ongerenderd zijn. | Jinja2 is gerenderd met strict variable checks. |
| Geschikt voor schrijven en review. | Geschikt voor uitvoeren, audit en reproductie. |

De waarde zit vooral in:

- traceerbaarheid: `source_hash`, `config_hash` en `schema_hash`;
- reproduceerbaarheid: dezelfde inputs leveren hetzelfde promptdeel op;
- runtime-scheiding: productie gebruikt artifacts, niet losse bronprompts;
- contractkoppeling: de prompt verwijst naar het JSON Schema waarmee output
  gevalideerd moet worden;
- reviewbaarheid: wijzigingen in source en compiled artifact zijn samen
  zichtbaar in Git.

Gebruik dus `.md` of `.md.j2` om prompts te schrijven. Gebruik `.mdc` om prompts
uit te voeren.

Een `.mdc` artifact kan groter zijn dan de oorspronkelijke `.md`. Dat is
verwacht: de runtimeversie bevat naast de prompt ook frontmatter, hashes,
schema/config-verwijzingen en compiler metadata. Groter is dus geen probleem
zolang de extra inhoud traceerbare runtimecontext is.

De bronprompt blijft wel belangrijk. `promptc` maakt geen slechte of onvolledige
prompt automatisch goed; de input moet zelf al een goede prompt zijn. Compile
voegt contract, metadata en reproduceerbaarheid toe, maar vervangt geen prompt
engineering of inhoudelijke review.

Performance is geen primaire claim. Compiled Markdown kan wel runtime-overhead
verminderen, omdat template-rendering, sidecar-resolutie, metadata-opbouw en
hashberekening al tijdens compile time plaatsvinden. De daadwerkelijke winst
hangt af van promptgrootte, templatecomplexiteit en hoe vaak de runtime prompts
laadt. Behandel performance daarom als een mogelijk secundair voordeel dat met
benchmarks moet worden onderbouwd.

## Installatie

Gebruik altijd `uv` binnen de lokale `.venv`.

```text
uv venv .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
```

## Quickstart

Compileer de FA-agent fixture:

```text
promptc compile --input tests/fixtures/markdown/fa_agent/prompt-fa-agent.md
```

Omdat de sidecars naast de prompt staan, leidt `promptc` deze paden af:

```text
tests/fixtures/markdown/fa_agent/prompt-fa-agent.config.yaml
tests/fixtures/markdown/fa_agent/prompt-fa-agent.schema.json
tests/fixtures/markdown/fa_agent/prompt-fa-agent.mdc
```

Voor inspectie zonder output te schrijven:

```text
promptc compile --input tests/fixtures/markdown/fa_agent/prompt-fa-agent.md --dryrun --inspect
```

## Examples En Best Practices

Deze repo gebruikt `examples/` niet alleen als demo, maar ook als praktische
best-practice documentatie. De voorbeelden laten zien hoe je prompts modelleert
als typed function calls met expliciete runtime input en output contracts.

Start hier:

```text
guideline-prompt.md
examples/fa-agent/README.md
examples/fa-llm-prompt/README.md
```

De guideline beschrijft het gebruik van `promptc`, de sidecar convention en de
rol van compiled Markdown. Het FA Agent voorbeeld laat zien hoe een reusable
prompt wordt gecompileerd terwijl runtime input, zoals een `stock`, pas bij
uitvoering wordt aangeleverd. Het FA LLM Prompt voorbeeld laat zien hoe een
agentic prompt samen met aangeleverde brondata wordt verpakt tot een concrete
LLM prompt.

## Commands

### Compile

```text
promptc compile --input <prompt.md>
```

Expliciete paden kunnen ook:

```text
promptc compile \
  --input agents/risk_agent.md \
  --config configs/risk_agent.yaml \
  --schema schemas/risk_verdict.schema.json \
  --output compiled/risk_agent.mdc
```

Opties:

- `--optimize`: normaliseer de gerenderde prompt voor runtime;
- `--inspect`: voeg inspectiemetadata toe aan JSON stdout;
- `--dry-run` of `--dryrun`: valideer en render zonder `.mdc` te schrijven.
- `--verbose` of `-v`: schrijf resolved paths en diagnostics naar stderr.

### Validate

```text
promptc validate --input <prompt.md>
```

`validate` gebruikt dezelfde sidecar discovery als `compile`, maar schrijft geen
artifact.

## Sidecar Convention

Voor een prompt:

```text
prompt-fa-agent.md
```

verwacht `promptc` standaard:

```text
prompt-fa-agent.config.yaml
prompt-fa-agent.schema.json
prompt-fa-agent.mdc
```

Bij een `.md.j2` template wordt dezelfde basisnaam gebruikt:

```text
risk-agent.md.j2
risk-agent.config.yaml
risk-agent.schema.json
risk-agent.mdc
```

## MDC Output

Een `.mdc` artifact bestaat uit YAML frontmatter gevolgd door de gerenderde
prompttekst.

Voorbeeld:

```yaml
---
input_path: tests/fixtures/markdown/fa_agent/prompt-fa-agent.md
compiled_at: '2026-06-11T20:32:55+00:00'
compiler_version: 0.1.0
config_hash: c238ff78cf3a3caa6962ab3707844b41374177ad94e1429d7b261bd7dcac5db0
config_path: tests/fixtures/markdown/fa_agent/prompt-fa-agent.config.yaml
schema_hash: 8e5ef3b4f6f46b342f81c4482a14f9b068194965cb99ca737778bd30c9db751d
schema_path: tests/fixtures/markdown/fa_agent/prompt-fa-agent.schema.json
source_hash: fc90f0e501fa5eef06a8a91c218bab1b08c15ee0608b61eb21e3857a5b815e72
---
```

stdout blijft machineleesbare JSON. De promptinhoud zelf gaat naar het `.mdc`
bestand, niet naar stdout.

## Stdin, Stdout, Stderr En Exit Codes

`promptc` kan prompttekst ook via stdin lezen:

```text
promptc compile --input - --config prompt.config.yaml --schema prompt.schema.json --output prompt.mdc
```

Bij `--input -` zijn `--config` en `--schema` verplicht, omdat sidecars niet van
stdin kunnen worden afgeleid. `--output` is verplicht tenzij `--dryrun` wordt
gebruikt.

- stdin: prompt source wanneer `--input -` wordt gebruikt;
- stdout: altijd machineleesbare JSON;
- stderr: diagnostics, validatiefouten en `--verbose` output;
- exit code `0`: success;
- exit code `1`: verwachte runtimefout;
- exit code `2`: invalid input, CLI usage error of contract violation;
- exit code `3`: ontbrekende promptbron;
- exit code `4`: output write failed.

## Schema Generatie

`promptc` maakt geen input- of outputschema's. Die contracten worden door de
client geleverd. `promptc` consumeert het outputschema als sidecar, valideert
dat het geldige JSON Schema is en neemt de `schema_hash` op in de `.mdc`.

Als een client hulp nodig heeft om een outputschema te ontwerpen, valt die stap
buiten `promptc`. Dat kan bijvoorbeeld met Codex of een andere agentstap.

Deze repo bevat wel een compileerbare prompt voor die externe stap:

```text
agents/prompt-generate-schema.md
agents/prompt-generate-schema.mdc
```

De door de client goedgekeurde schema-output wordt daarna als
`<prompt>.schema.json` sidecar opgeslagen en door `promptc` gebruikt.

## Projectstructuur

```text
agents/
  prompt-generate-schema.md
  prompt-generate-schema.mdc
  prompt-prompt-review.md
  prompt-prompt-review.mdc
contracts/
  prompt-compiler.v1.yaml
  prompt-compiler.input.schema.json
  prompt-compiler.output.schema.json
docs/
  outline.md
examples/
  fa-agent/
  fa-llm-prompt/
guideline-prompt.md
runbook/
  runbook.md
src/
  prompt_compiler/
tests/
  fixtures/markdown/
  system/
  unit/
```

## Tests En Checks

De testset heeft twee lagen:

- unit tests voor pure functies, modelgedrag, rendering en hashing;
- systeemtests voor CLI-flow en fixture-runs.

Draai:

```text
uv run pytest
uv run ruff check .
uv run pyright
```

## Ontwikkelafspraken

- Alle Python tooling draait via `uv` in `.venv`.
- Dependencies staan in `pyproject.toml`, niet in `requirements.txt`.
- stdout is JSON voor machineverwerking.
- stderr is alleen voor diagnostics.
- Secrets worden niet gelogd of naar artifacts geschreven.
- Bij wijziging van een prompt moet het bijbehorende `.mdc` artifact opnieuw
  gegenereerd en mee gecommit worden.

## Relatie Tot Tools Repo

Tijdens ontwikkeling is `../Tools` alleen referentie voor de contract-first
CLI-guidelines. `promptc` hergebruikt geen convertertools of runtime tooling uit
die repo.

Bij oplevering wordt deze compiler zelf in de Tools repo ondergebracht en
worden contracten, schema's, runbook en registry-entry daar rechtgetrokken.
