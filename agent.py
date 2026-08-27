import os

from dotenv import load_dotenv
from langchain.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from pydantic import SecretStr
from tenacity import retry, stop_after_attempt, wait_exponential

from logging_config import get_logger
from models import Invoice

load_dotenv()
logger = get_logger()

MAX_VALIDATION_RETRIES = 3

SYSTEM_PROMPT = (
    "You extract structured invoice data from messy, unstructured text. "
    "Fill in every field of the schema, using the numbers exactly as they "
    "appear in the source text."
)


def _build_llm() -> ChatGroq:
    return ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=SecretStr(os.getenv("AI_KEY", "")),
        temperature=0,
    )


@retry(wait=wait_exponential(multiplier=1, min=1, max=10), stop=stop_after_attempt(3))
def _call_llm(structured_llm, messages):
    """Retries on transient API errors (rate limits, timeouts) with backoff."""
    return structured_llm.invoke(messages)


def extract_invoice(raw_text: str) -> Invoice:
    """Turns messy text into a validated Invoice.

    Feeds each Pydantic validation failure back to the model as extra
    context and re-asks, up to MAX_VALIDATION_RETRIES times.
    """
    llm = _build_llm()
    structured_llm = llm.with_structured_output(Invoice, include_raw=True)

    messages = [SystemMessage(SYSTEM_PROMPT), HumanMessage(raw_text)]

    last_error = None
    for attempt in range(1, MAX_VALIDATION_RETRIES + 1):
        logger.info("attempt_started", extra={"extra_data": {"attempt": attempt}})

        result = _call_llm(structured_llm, messages)
        raw_message = result.get("raw")
        parsing_error = result.get("parsing_error")
        parsed = result.get("parsed")

        if parsing_error is None and parsed is not None:
            logger.info(
                "attempt_succeeded",
                extra={"extra_data": {"attempt": attempt}},
            )
            return parsed

        last_error = parsing_error
        logger.error(
            "attempt_failed",
            extra={
                "extra_data": {
                    "attempt": attempt,
                    "reason": str(parsing_error),
                    "raw_output": str(getattr(raw_message, "content", raw_message)),
                }
            },
        )

        messages.append(
            HumanMessage(
                f"Your previous answer was invalid: {last_error}. "
                "Correct the numbers so they are internally consistent and "
                "return the full corrected structured output."
            )
        )

    raise RuntimeError(
        f"Failed to extract a valid invoice after {MAX_VALIDATION_RETRIES} attempts: {last_error}"
    )
