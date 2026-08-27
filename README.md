# Structured Output Agent

An agent that takes messy, unstructured text and forces it into a strict,
nested Pydantic schema. It validates the result, auto-retries on failure by
feeding the validation error back into the next prompt, and logs every
attempt (success or failure) as structured JSON.

## How it works

1. `models.py` — a nested Pydantic schema: `Invoice` contains a list of
   `LineItem` sub-models. `field_validator` checks each line item's math
   (`line_total == quantity * unit_price`); `model_validator` checks the
   invoice-level math (`subtotal` == sum of line totals, `total` ==
   `subtotal + tax`).
2. `agent.py` — calls the LLM via `with_structured_output(Invoice)`. If the
   model's output fails Pydantic validation, the error is caught, logged,
   and fed back to the model as a follow-up message asking it to correct
   itself. This repeats up to 3 times before giving up. A separate
   `tenacity` retry with exponential backoff handles transient API errors
   (rate limits, timeouts) on each individual LLM call.
3. `logging_config.py` — structured JSON logging (no `print`s) to both the
   console and `agent.log`, recording each attempt, its outcome, and on
   failure the reason plus the raw model output.
4. `demo.py` — feeds an intentionally messy/inconsistent invoice
   description to the agent and prints the recovered, self-consistent
   `Invoice`.

## Setup

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Create a `.env` file with a Groq API key:

```
AI_KEY=your_groq_api_key
```

## Run

```bash
uv run python main.py
```

This runs the demo: it prints the messy input, shows each extraction
attempt in the logs (including any validation failures and retries), and
finally prints the recovered, validated `Invoice` as JSON.

## Project layout

```
models.py           # Nested Pydantic schema (Invoice -> LineItem) + validators
agent.py            # LLM call, validation-error re-prompt loop, tenacity backoff
logging_config.py   # JSON log formatter/handlers
demo.py             # Messy-input -> recovery demo
main.py             # Entry point, runs the demo
```
