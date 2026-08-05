"""Content analyzer - text-based analysis of prompts & scripts.

Used by evaluation to compute semantic overlap (keyword Jaccard) between
the requested prompt and the actual generated content description.
"""
from __future__ import annotations

import re
from typing import Any


def tokenize(text: str) -> set[str]:
    """Tokenize text into lowercase words (EN) + CJK bigrams."""
    tokens: set[str] = set()
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    tokens.update(words)
    # CJK bigrams
    cjk = re.findall(r"[\u4e00-\u9fff]", text)
    for i in range(len(cjk) - 1):
        tokens.add(cjk[i] + cjk[i + 1])
    return tokens


def jaccard_similarity(a: str, b: str) -> float:
    """Jaccard similarity between two texts (0..1)."""
    set_a, set_b = tokenize(a), tokenize(b)
    if not set_a or not set_b:
        return 0.0
    inter = set_a & set_b
    union = set_a | set_b
    return len(inter) / len(union)


def keyword_coverage(prompt: str, description: str) -> dict[str, Any]:
    """Compute how much of the prompt vocabulary appears in the description."""
    p_tokens = tokenize(prompt)
    d_tokens = tokenize(description)
    if not p_tokens:
        return {"coverage": 0.0, "missing": []}
    missing = [t for t in p_tokens if t not in d_tokens]
    coverage = 1.0 - (len(missing) / len(p_tokens))
    return {"coverage": round(coverage, 3), "missing": missing[:20]}


__all__ = ["tokenize", "jaccard_similarity", "keyword_coverage"]
