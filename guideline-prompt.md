# Prompt Guideline

Deze guideline beschrijft hoe je prompts in dit project modelleert en compileert
met `promptc`.

## Kernidee

Behandel een prompt als een kleine functie met expliciete input en output:

```text
analyse(stock: string) -> FundamentalAnalysisResult
```

De Markdown prompt is de menselijke bron. De `.mdc` output is het runtime
artifact dat door een agent, runner of orchestration-laag geladen kan worden.

`promptc` voert geen model uit en genereert geen schema's. De compiler maakt een
reproduceerbaar artifact op basis van:

- een promptbron;
- een config sidecar;
- een client-owned output JSON Schema.

## Bestanden

Gebruik per prompt dezelfde basisnaam:

```text
prompt-fa-agent.md
prompt-fa-agent.config.yaml
prompt-fa-agent.schema.json
prompt-fa-agent.mdc
```

Wanneer runtime input expliciet moet worden vastgelegd, leg die apart vast:

```text
prompt-fa-agent.input.schema.json
```

Het input schema is documentatie en contract voor de client of runtime. Het
wordt niet door `promptc` gemaakt.

## Prompt Als Function Call

Modelleer variabele runtimegegevens als input, niet als aparte compiled prompts.

Goed:

```text
analyse(stock: string)
```

Met een prompttemplate:

```markdown
Evaluate this company:

{{ stock }}
```

Compileer dan eenmalig de reusable prompt:

```text
promptc compile --input examples/fa-agent/prompt-fa-agent.md
```

De runtime levert later bijvoorbeeld `{ "stock": "ASML" }` aan de agent of
template/rendering-laag. Compileer dus niet opnieuw per aandeel.

## Output Contract

De client bepaalt welk resultaat verwacht wordt. Leg dat vast in:

```text
prompt-fa-agent.schema.json
```

`promptc` valideert dat dit geldig JSON Schema is en neemt de `schema_hash` op
in de `.mdc`. Daardoor is later zichtbaar met welk outputcontract de prompt is
gecompileerd.

Wanneer er geen schema is, is de runtime-output minder goed controleerbaar.
Gebruik daarom voor productieprompts altijd een output schema.

## Compile Workflow

Gebruik de standaard sidecar convention:

```text
promptc compile --input path/to/prompt.md
```

Voor controle zonder bestand te schrijven:

```text
promptc compile --input path/to/prompt.md --dryrun --inspect
```

Voor extra diagnostics:

```text
promptc compile --input path/to/prompt.md --verbose
```

`stdout` is machineleesbare JSON. Diagnostics en verbose output gaan naar
`stderr`.

## Review En Commit

Bij een promptwijziging horen meestal meerdere bestanden in dezelfde wijziging:

- de source prompt;
- de config sidecar wanneer compile-instellingen wijzigen;
- het output schema wanneer het runtimecontract wijzigt;
- het opnieuw gegenereerde `.mdc` artifact.

Review de `.md` als bron en de `.mdc` als artifact. Een `.mdc` kan groter zijn
dan de source prompt omdat metadata, hashes en schema/config-verwijzingen worden
toegevoegd.

## Voorbeelden

De map `examples/` bevat praktische best-practice voorbeelden. Start met:

```text
examples/fa-agent/
```

Dat voorbeeld laat zien hoe je een prompt als typed function call modelleert,
hoe input en output contracts naast de prompt staan en welke rol de compiled
`.mdc` heeft bij runtimegebruik.

## Review

Clients kunnen prompts automatisch laten beoordelen tegen deze guideline met:

```text
agents/prompt-prompt-review.md
```

Die review-prompt verwacht de source prompt, deze guideline en optioneel de
function signature, input schema en output schema. De review-output is JSON en
kan door clients worden gebruikt als pre-compile of pre-commit kwaliteitscheck.
