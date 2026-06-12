# FA Agent Example

This example models the Fundamental Analysis Agent as a typed prompt function:

```text
analyse(stock: string, resources: Resource[]) -> FundamentalAnalysisResult
```

The compiled artifact is not tied to one ticker. It is a reusable runtime
template that expects `stock` and client-supplied `resources` as input.

## Agentic Prompt, Not LLM Prompt

This example is an agentic prompt. It describes the responsibility, boundaries,
runtime inputs and output contract of the Fundamental Analysis Agent.

It is not yet the final LLM prompt for a model call. A future LLM prompt example
can show how previously collected search or market data is packed into tokens
and passed to the model context.

The LLM prompt must receive Yahoo Finance data, filings, transcripts or other
source data as supplied context. It should not instruct the model to search for
those sources itself.

See `../fa-llm-prompt/` for the companion example that turns this agentic prompt
and supplied source data into a concrete LLM prompt template.

## Files

```text
prompt-fa-agent.md
prompt-fa-agent.config.yaml
prompt-fa-agent.input.schema.json
prompt-fa-agent.schema.json
prompt-fa-agent.mdc
runtime-input.example.json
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
  "stock": "AAPL",
  "resources": [
    {
      "id": "src-001",
      "source": "Yahoo Finance",
      "resource_type": "market_data",
      "url": "https://finance.yahoo.com/quote/AAPL",
      "retrieved_at": "2026-06-12T09:00:00Z",
      "title": "Apple Inc. quote summary",
      "content": "Client-provided market data snapshot."
    }
  ]
}
```

Conceptually:

```text
prompt-fa-agent.mdc
  + stock=AAPL
  + resources=[Yahoo Finance snapshot, filings, transcripts]
  -> agent runtime prepares concrete LLM request
  -> JSON response matching prompt-fa-agent.schema.json
```

`promptc` does not execute the model and does not decide which stock to analyze.
It compiles the prompt function artifact. The runtime system is responsible for
binding `stock`, supplying `resources` and calling the model.

## Runtime Input

The runtime input is intentionally explicit:

```text
analyse(stock: string, resources: Resource[])
```

This input can be represented as JSON:

```json
{
  "stock": "AAPL",
  "resources": [
    {
      "id": "src-001",
      "source": "Yahoo Finance",
      "resource_type": "market_data",
      "url": "https://finance.yahoo.com/quote/AAPL",
      "retrieved_at": "2026-06-12T09:00:00Z",
      "content": "Client-provided market data snapshot."
    }
  ]
}
```

The client owns this contract. In this example the client supplies:

```text
prompt-fa-agent.input.schema.json
```

The `resources` array is the evidence boundary for the agent. A client may
collect resources from Yahoo Finance, SEC EDGAR, company annual reports,
earnings transcripts or internal data stores, but the prompt instructs the
agent to use only the supplied resources. This makes the example more
restricted and easier to audit.

The resource collection step is outside this example. The collected data must be
included in the runtime payload as text, normalized data or source excerpts
before the LLM call is made.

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

In this example, evidence fields are objects with a `resource_id`. That keeps
the output contract aligned with the restricted input resources.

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

## Source Resource Example

See:

```text
runtime-input.example.json
```

That file is intentionally a runtime input example, not a compile input.
`promptc` compiles the reusable prompt. The client or runtime collects the
actual sources and binds them when calling the compiled prompt.
