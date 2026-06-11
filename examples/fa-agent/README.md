# FA Agent Example

This example models the Fundamental Analysis Agent as a typed prompt function:

```text
analyse(stock: string) -> FundamentalAnalysisResult
```

The compiled artifact is not tied to one ticker. It is a reusable runtime
template that expects `stock` as input.

## Files

```text
prompt-fa-agent.md
prompt-fa-agent.config.yaml
prompt-fa-agent.schema.json
prompt-fa-agent.mdc
```

## Compile

From the repository root:

```text
promptc compile --input examples/fa-agent/prompt-fa-agent.md --inspect
```

Because the config, schema and output sidecars sit next to the prompt, `promptc`
resolves them automatically:

```text
examples/fa-agent/prompt-fa-agent.config.yaml
examples/fa-agent/prompt-fa-agent.schema.json
examples/fa-agent/prompt-fa-agent.mdc
```

## Runtime Use

At runtime, the caller supplies a concrete stock value:

```json
{
  "stock": "AAPL"
}
```

Conceptually:

```text
prompt-fa-agent.mdc
  + stock=AAPL
  -> concrete LLM request
  -> JSON response matching prompt-fa-agent.schema.json
```

`promptc` does not execute the model and does not decide which stock to analyze.
It compiles the prompt function artifact. The runtime system is responsible for
binding `stock` and calling the model.

## Why Not Compile Per Stock

Avoid generating one artifact per ticker, such as:

```text
prompt-fa-agent-AAPL.mdc
prompt-fa-agent-MSFT.mdc
```

That would version runtime calls instead of the prompt definition. The prompt
definition should be stable; `stock` is input to the function call.

## Output Contract

The expected LLM response is described by:

```text
prompt-fa-agent.schema.json
```

The compiled `.mdc` includes the `schema_hash`, so runtime tooling can verify
which output contract belongs to the prompt artifact.
