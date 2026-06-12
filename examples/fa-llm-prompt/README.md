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
  -> client builds provider-specific model call
  -> JSON matching prompt-fa-llm.schema.json
```

The source data is supplied by the client or runtime before the LLM call. The
model should not search for Yahoo Finance, filings or transcripts itself.

## LLM Provider Independence

This project stays independent of a specific LLM provider. `promptc` compiles
the reusable prompt artifact; it does not define how NVIDIA or another provider
expects prompt text, model context, files or tool results in its API.

The client decides how to build the actual model call. Depending on the
provider, the source data may be:

- packed into one prompt/message payload;
- supplied through a separate model-context field;
- attached as provider-supported file or retrieval context;
- split across multiple messages.

The important rule is simple: the model can only reason over data that the
provider makes available in the model context for that call.

`llm-call.packed.example.json` demonstrates a portable packed-message shape for
documentation and demos. It is not a required provider integration format.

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
providers or call formats, while this LLM prompt example documents the runtime
inputs and one possible packed representation.

## Demonstrating The Final Prompt

Use this file when you want to show what the model-facing prompt looks like
after runtime binding:

```text
rendered-llm-prompt.example.md
```

It includes an excerpt of the compiled agentic FA prompt plus packed sample
source data. Real runtime calls should replace the sample `content` fields with
actual collected source text or normalized data.
