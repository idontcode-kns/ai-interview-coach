"""
Cheap, deterministic filler-word counting — no LLM call needed for this part.
Regex over the transcript is fast and free; only the qualitative feedback
generation needs the LLM.
"""
import re

FILLER_PATTERNS = [
    r"\bum+\b", r"\buh+\b", r"\ber+\b", r"\blike\b", r"\byou know\b",
    r"\bbasically\b", r"\bactually\b", r"\bi mean\b", r"\bsort of\b", r"\bkind of\b",
]

_COMPILED = re.compile("|".join(FILLER_PATTERNS), flags=re.IGNORECASE)


def count_filler_words(text: str) -> dict:
    matches = _COMPILED.findall(text)
    word_count = max(len(text.split()), 1)
    return {
        "filler_count": len(matches),
        "filler_rate_per_100_words": round(len(matches) / word_count * 100, 2),
    }
