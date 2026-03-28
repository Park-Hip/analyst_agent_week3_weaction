from __future__ import annotations

from dataclasses import dataclass

from src.core.config import settings
from src.governance.guardrails import sanitize_query


@dataclass(frozen=True)
class ProcessedQuery:
    original: str
    normalized: str
    truncated: bool


def process_query(query: str) -> ProcessedQuery:
    normalized = sanitize_query(query)
    truncated = len(normalized) > settings.max_query_chars
    if truncated:
        normalized = normalized[: settings.max_query_chars]
    return ProcessedQuery(original=query, normalized=normalized, truncated=truncated)
