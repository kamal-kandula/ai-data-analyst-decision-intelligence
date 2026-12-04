"""LLM-assisted natural-language planning constrained by the semantic catalog."""
from __future__ import annotations

import json
import os

from .semantic import METRICS, DIMENSIONS, validate_plan


def plan_question(question: str) -> dict:
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question must be non-empty")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("LLM query planning requires pip install -e '.[llm]'") from exc
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": (
                "Map the user question to JSON only with keys metric, dimension, aggregation. "
                f"Allowed metrics: {json.dumps(METRICS)}. Allowed dimensions: {json.dumps(list(DIMENSIONS))}. "
                "Use null dimension for an overall result. Never invent a field, metric, filter, or SQL. "
                "If the question cannot be mapped, choose revenue with null dimension."
            )},
            {"role": "user", "content": question},
        ],
    )
    raw = response.choices[0].message.content or "{}"
    return validate_plan(json.loads(raw))
