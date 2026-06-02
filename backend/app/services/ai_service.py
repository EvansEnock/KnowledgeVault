from app.core.config import OPENAI_API_KEY
from app.core.logger import logger


from openai import OpenAI
import logging

logger = logging.getLogger(__name__)

client = OpenAI(api_key=OPENAI_API_KEY)

MAX_INPUT_CHARS = 10_000


def summarize(text: str) -> str:
    """
    Summarise text using OpenAI.
    Falls back to an excerpt when unavailable.
    """

    if not text.strip():
        return ""

    if not OPENAI_API_KEY:
        logger.warning(
            "OPENAI_API_KEY not configured; using excerpt fallback"
        )
        return _excerpt_fallback(text)

    try:
        text = text[:MAX_INPUT_CHARS]

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert note summarizer. "
                        "Return a concise summary of the user's text in 2-3 sentences. "
                        "Preserve important facts, names, dates, and action items."
                    ),
                },
                {
                    "role": "user",
                    "content": text,
                },
            ],
            max_tokens=200,
            temperature=0.3,
        )

        summary = response.choices[0].message.content.strip()

        if not summary:
            raise ValueError("Model returned empty summary")

        return summary.strip()

    except Exception:
        logger.exception("AI summarization failed")
        return _excerpt_fallback(text)


def _excerpt_fallback(text: str, max_chars: int = 200) -> str:
    """Return the first `max_chars` characters as a plain excerpt."""
    excerpt = text[:max_chars].strip()
    return excerpt + ("…" if len(text) > max_chars else "")
