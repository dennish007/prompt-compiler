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
prompt-fa-agent.input.schema.json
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

## Runtime Input

The runtime input is intentionally small:

```text
analyse(stock: string)
```

This input can be represented as JSON:

```json
{
  "stock": "AAPL"
}
```

The client owns this contract. In this example the client supplies:

```text
prompt-fa-agent.input.schema.json
```

Some clients may prefer a Python/Pydantic input block instead of JSON Schema.
That is a client choice. The important part is that the runtime input contract
is known before execution. `promptc` does not create this input contract.

## Runtime Output

The runtime output is expected to be a simple verdict-style contract:

```text
FundamentalAnalysisResult
```

Conceptually this is the output of:

```text
analyse(stock: string) -> FundamentalAnalysisResult
```

The client also owns the output contract. In this example the client supplies it
as JSON Schema:

```text
prompt-fa-agent.schema.json
```

Other clients may model the same contract as a Pydantic output block. That is
also valid. `promptc` does not create the output contract; it only consumes the
output schema sidecar so the compiled artifact can be linked to a stable output
contract through `schema_hash`.

Because input and output contracts are sidecars, the prompt body does not need a
long final "return JSON only" section. Those requirements belong in the runtime
contract and schema.

## Why Not Compile Per Stock

Avoid generating one artifact per ticker, such as:

```text
prompt-fa-agent-AAPL.mdc
prompt-fa-agent-MSFT.mdc
```

That would version runtime calls instead of the prompt definition. The prompt
definition should be stable; `stock` is input to the function call.

## Output Contract Sidecar

The expected LLM response is described by:

```text
prompt-fa-agent.schema.json
```

The compiled `.mdc` includes the `schema_hash`, so runtime tooling can verify
which output contract belongs to the prompt artifact.
