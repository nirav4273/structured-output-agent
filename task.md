01 — Structured Output Agent
What to build: An agent that takes messy/unstructured text, forces LLM output into a strict Pydantic schema, validates it, auto-retries on failure (feeding the error back into the next prompt), and logs every failure with reason + raw output.

Core features:
Nested Pydantic schema (not flat) — e.g., an invoice with a list of line items, each with its own sub-model
Validation error → re-prompt loop (cap at 3 retries)
Structured JSON logging (not print statements)
Demo script: feed intentionally messy input → show recovery

Keywords/topics:
Pydantic: BaseModel, Field, field_validator, model_validator, nested models
LangChain: with_structured_output(), tool/function calling schemas
Output parsers: PydanticOutputParser, OutputFixingParser, RetryWithErrorOutputParser
Python logging module (handlers, formatters, log levels)
tenacity for retry/backoff logic
