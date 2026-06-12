# FA LLM Prompt Example

This example sits next to `examples/fa-agent/`.

The FA agent example is an agentic prompt. It defines the agent contract:

```text
analyse(stock: string, resources: Resource[]) -> FundamentalAnalysisResult
```

This example shows the next step: turning that agentic prompt plus collected
source data into a concrete LLM prompt template.

## Files

```text
prompt-fa-llm.md
prompt-fa-llm.config.yaml
prompt-fa-llm.input.schema.json
prompt-fa-llm.schema.json
prompt-fa-llm.mdc
runtime-input.example.json
llm-call.packed.example.json
rendered-llm-prompt.example.md
```

## Compile

From the repository root:

```text
promptc compile --input examples/fa-llm-prompt/prompt-fa-llm.md
```

This compiles the reusable LLM prompt template. It does not insert live Yahoo
Finance data during compile time.

## Runtime Flow

Conceptually:

```text
examples/fa-agent/prompt-fa-agent.mdc
  + runtime-input.example.json
  + collected Yahoo Finance or filing data
  -> bind prompt-fa-llm.mdc at runtime
  -> concrete LLM request
  -> JSON matching prompt-fa-llm.schema.json
```

The source data is supplied by the client or runtime before the LLM call. The
model should not search for Yahoo Finance, filings or transcripts itself.

## Packed Or Separate Context

For a portable demo, pack the source data into the LLM prompt/messages. That is
what `llm-call.packed.example.json` demonstrates.

Some model providers may support separate fields for files, retrieved context or
tool results. That can be valid, including with NVIDIA-style model gateways, if
the provider makes that data available to the model as context for the call.

The important rule is simple: the model can only reason over data that is in its
context. If a provider-specific field does not inject the data into context, the
prompt cannot rely on it.

## What `promptc` Compiles

`promptc` compiles the prompt template:

```text
prompt-fa-llm.md
  + prompt-fa-llm.config.yaml
  + prompt-fa-llm.schema.json
  -> prompt-fa-llm.mdc
```

Runtime values are not compiled:

- `agentic_prompt`
- `stock`
- `resources`
- `output_schema`

Those values are bound later by the client or runtime when preparing the actual
LLM request.

Do not compile a new `.mdc` per search result or ticker for normal runtime use.
The rendered prompt with packed source data is a runtime product, not a source
artifact to version as the canonical prompt.

## Why Use The Compiled Agentic Prompt As Input

The LLM prompt receives the agentic prompt as controlling instructions so the
runtime can keep the agent contract separate from provider-specific call
packing.

That means the same FA agentic prompt can be reused with different model
providers or call formats, while the LLM prompt example demonstrates one
concrete packed-message shape.

## Demonstrating The Final Prompt

Use this file when you want to show what the model-facing prompt looks like
after runtime binding:

```text
rendered-llm-prompt.example.md
```

It includes an excerpt of the compiled agentic FA prompt plus packed sample
source data. Real runtime calls should replace the sample `content` fields with
actual collected source text or normalized data.
