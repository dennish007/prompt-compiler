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

```mermaid
flowchart TD
    A["User runs: promptc compile --input prompt.md"] --> B["Resolve paths"]
    B --> C{"--config supplied?"}
    C -->|Yes| C1["Use explicit config path"]
    C -->|No| C2["Use sidecar: prompt.config.yaml"]
    B --> D{"--schema supplied?"}
    D -->|Yes| D1["Use explicit schema path"]
    D -->|No| D2["Use sidecar: prompt.schema.json"]
    B --> E{"--output supplied?"}
    E -->|Yes| E1["Use explicit output path"]
    E -->|No| E2["Use sidecar: prompt.mdc"]

    C1 --> F["Read prompt, config, schema"]
    C2 --> F
    D1 --> F
    D2 --> F
    E1 --> G["Output target known"]
    E2 --> G

    F --> H{"All files exist?"}
    H -->|No| X["Fail: JSON stdout status=error, stderr diagnostics, exit code 3"]
    H -->|Yes| I["Load YAML config with safe_load"]
    I --> J["Validate config with Pydantic"]
    J --> K["Load JSON Schema"]
    K --> L{"Schema is valid JSON Schema?"}
    L -->|No| Y["Fail: JSON stdout status=error, stderr diagnostics, exit code 2"]
    L -->|Yes| M["Render prompt with Jinja2 StrictUndefined"]
    M --> N{"Missing template variable?"}
    N -->|Yes| Y
    N -->|No| O{"--optimize?"}
    O -->|Yes| P["Normalize rendered prompt"]
    O -->|No| Q["Keep rendered prompt"]
    P --> R["Build MDC frontmatter"]
    Q --> R
    R --> S["Add source_hash, config_hash, schema_hash, compiler_version, compiled_at"]
    S --> T{"--dryrun?"}
    T -->|Yes| U["Do not write .mdc; JSON stdout status=ok"]
    T -->|No| V["Write .mdc artifact; JSON stdout status=ok"]
```

## Input En Output

Minimale input:

- input prompt source: `.md`, `.md.j2` of stdin via `--input -`;
- config: YAML;
- schema: JSON Schema.

De config en het schema mogen expliciet via CLI-opties worden meegegeven, of
via sidecars naast de prompt staan. Zonder config of schema kan `promptc` niet
compileren, omdat de output dan niet reproduceerbaar of contractueel
traceerbaar is.

Output:

- JSON stdout met status, paden, warnings, metadata en eventuele error;
- `.mdc` artifact, behalve bij `--dryrun`;
- diagnostics naar stderr bij fouten.

De `.mdc` bevat YAML frontmatter met hashes en compiler metadata, gevolgd door
de gerenderde prompttekst.

## Schema Moment

Een schema moet bestaan voordat `promptc compile` of `promptc validate` kan
slagen. `promptc` valideert dat het schema syntactisch geldige JSON Schema is
en neemt de `schema_hash` op in het `.mdc` artifact.

Zonder schema:

- sidecar discovery zoekt `<prompt>.schema.json`;
- als die ontbreekt, faalt de run met JSON stdout `status=error`;
- stderr bevat de diagnostiek;
- er wordt geen `.mdc` geschreven.

Als schema-inhoud nog ontworpen moet worden, gebeurt dat buiten `promptc`,
bijvoorbeeld met Codex en de compileerbare prompt
`agents/prompt-generate-schema.mdc`. De resulterende JSON Schema wordt daarna
als sidecar opgeslagen.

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

## Waarde Van Compiled Markdown

Gewone Markdown blijft de source of truth voor mensen. Het is de plek waar een
prompt wordt geschreven, besproken en gereviewd. Compiled Markdown is de
runtimevorm van die prompt.

Het verschil is bewust:

| Aspect | Gewone Markdown | Compiled Markdown |
| --- | --- | --- |
| Doel | Schrijven en reviewen. | Uitvoeren en auditen. |
| Metadata | Staat los in config/schema. | Zit in YAML frontmatter. |
| Template state | Kan Jinja2-variabelen bevatten. | Is volledig gerenderd. |
| Contract | Impliciet of naastliggend. | Expliciet gekoppeld via `schema_hash`. |
| Reproduceerbaarheid | Afhankelijk van externe context. | Bevat hashes en compiler version. |

Compiled Markdown voorkomt dat runtime tooling per ongeluk een verouderde,
ongeldige of niet-gevalideerde bronprompt uitvoert. De `.mdc` zegt: deze prompt
is gebouwd uit deze source, met deze config, dit schema en deze compiler.

Een `.mdc` artifact mag groter zijn dan de oorspronkelijke Markdownprompt. Dat
komt door YAML frontmatter, hashes, schema/config-verwijzingen, compiler
metadata en eventueel volledig gerenderde template-output. Grootte is daarom op
zich geen kwaliteitsprobleem; de vraag is of de extra inhoud runtimecontext
toevoegt die audit en reproductie ondersteunt.

De input blijft de inhoudelijke basis. `promptc` verwacht dat de bronprompt al
een goede prompt is. Compile voegt traceerbaarheid en contractkoppeling toe,
maar herstelt geen zwakke instructies, ontbrekende taakdefinitie of slechte
promptstructuur.

Bij promptwijzigingen moet daarom ook het `.mdc` artifact worden bijgewerkt.
`compile-all --check` moet later afdwingen dat committed artifacts nog gelijk
lopen met hun bronnen.

Performance is een mogelijk secundair voordeel, geen basisclaim. Een runtime die
direct `.mdc` laadt, hoeft niet opnieuw sidecars te vinden, Jinja2 te renderen,
hashes te berekenen of metadata samen te stellen. Voor kleine prompts zal dit
waarschijnlijk weinig uitmaken; bij grote templates, veel prompts of frequente
agentstarts kan het meetbaar worden. Dit moet met benchmarks worden bewezen
voordat performance als primaire reden wordt gebruikt.

## Commands

Eerste commandset:

- `promptc compile --input <prompt.md.j2> --config <config.yaml> --schema <schema.json> --output <artifact.mdc>`;
- `promptc validate --input <prompt.md.j2> --config <config.yaml> --schema <schema.json>`;
- `promptc compile-all`;
- `promptc compile-all --check`;
- `promptc contract --format json`.

Wanneer `--config`, `--schema` of `--output` ontbreken, leidt `promptc` deze af
van het inputpad. Voor `prompt-fa-agent.md` worden dat:

- `prompt-fa-agent.config.yaml`;
- `prompt-fa-agent.schema.json`;
- `prompt-fa-agent.mdc`.

## Schema Generatie

`promptc` maakt geen input- of outputschema's. Die contracten worden door de
client geleverd. `promptc` consumeert het outputschema als sidecar, valideert
dat het geldige JSON Schema is en neemt de `schema_hash` op in het `.mdc`
artifact.

Wanneer een schema uit een prompt moet worden ontworpen, gebeurt dat buiten
`promptc`, bijvoorbeeld met Codex.

Voor die externe stap beheert deze repo wel een compileerbare prompt:

- source: `agents/prompt-generate-schema.md`;
- artifact: `agents/prompt-generate-schema.mdc`.

De door de client goedgekeurde uitkomst van die externe schema-generatiestap
wordt daarna als `<prompt>.schema.json` sidecar naast de doelprompt opgeslagen
en door `promptc` gebruikt tijdens compile en validate.

`compile` is het hoofdcommando. Het ondersteunt deze uitbreidingsflags:

- `--optimize`: render en normaliseer de prompt naar een compacte runtimevorm;
- `--inspect`: voeg inspectiemetadata toe aan JSON stdout;
- `--dry-run` en alias `--dryrun`: valideer en render zonder `.mdc` te schrijven.
- `--verbose` en alias `-v`: schrijf resolved paths en diagnostics naar stderr.

## Contractregels

- stdout is machineleesbare JSON;
- stdin is prompt source wanneer `--input -` wordt gebruikt;
- promptinhoud wordt naar `.mdc` bestanden geschreven, niet naar stdout;
- stderr bevat alleen diagnostiek;
- secrets worden niet gelogd of naar artifacts geschreven;
- exit codes zijn voorspelbaar en gedocumenteerd.

## IO En Exit Codes

| Kanaal | Gebruik |
| --- | --- |
| stdin | Alleen prompt source wanneer `--input -` is gebruikt. |
| stdout | Altijd een JSON result object met `status`, paden, metadata, warnings en eventueel `error`. |
| stderr | Diagnostics, validatiefouten en extra `--verbose`/`-v` informatie. |
| bestanden | `.mdc` artifact bij succesvolle compile zonder `--dryrun`. |

| Exit code | Betekenis |
| --- | --- |
| `0` | Success. |
| `1` | Verwachte runtimefout. |
| `2` | Invalid input, CLI usage error of contract violation. |
| `3` | Ontbrekende prompt source, config of schema. |
| `4` | Output write failed. |

`--verbose` en `-v` mogen nooit stdout veranderen. Ze voegen alleen extra
diagnostics toe aan stderr, zodat stdout betrouwbaar machineleesbaar blijft.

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
