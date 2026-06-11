# Prompt Compile Best Practice

## Doel

Behandel prompts zoals software:

```text
source prompt
  -> compile
  -> runtime artifact
  -> execute
```

Geen directe executie van `.md` bestanden in productie.

---

## Structuur

```text
agents/
  risk_agent.md

configs/
  risk_agent.yaml

schemas/
  risk_verdict.schema.json

compiled/
  risk_agent.mdc
```

---

## Source of Truth

```text
.md
.yaml
.schema.json
```

Zijn de bronbestanden.

```text
.mdc
```

Is een gegenereerd en geversioneerd runtime-artifact.

---

## Compile Flow

```text
risk_agent.md
      +
risk_agent.yaml
      +
risk_verdict.schema.json
      ↓
promptc compile
      ↓
risk_agent.mdc
      ↓
Risk Agent CLI
      ↓
LLM
```

---

## Runtime Regel

Gebruik uitsluitend gecompileerde prompts:

```bash
risk-agent run compiled/risk_agent.mdc
```

Niet:

```bash
risk-agent run agents/risk_agent.md
```

---

## CI/CD

Voeg prompt compiling toe aan de build pipeline:

```bash
ruff check .
python -m compileall src
promptc compile-all
pytest
```

---

## Repository Strategie

Commit gecompileerde artifacts:

```text
compiled/*.mdc
```

naar Git.

Voordelen:

- volledige audit trail
- reproduceerbare runs
- duidelijke prompt verschillen
- versiebeheer van runtime prompts

---

## Metadata in MDC

Neem minimaal op:

```yaml
source_hash:
schema_hash:
config_hash:
compiler_version:
compiled_at:
```

---

## CI Validatie

Controleer dat committed artifacts up-to-date zijn:

```bash
promptc compile-all --check
```

Proces:

1. compile opnieuw
2. vergelijk met committed artifact
3. fail bij verschillen

---

## Conclusie

Behandel `promptc` zoals `compileall`:

```text
.md
  ↓
promptc
  ↓
.mdc
  ↓
agent execution
```

Voor productie worden uitsluitend `.mdc` bestanden uitgevoerd.
