"""Curated military-role to civilian-SOC translation (deterministic lookup).

This is the curated v0 seed: an editorial mapping, not a measured figure. It
gives the user's Claude grounded anchors for common trades; the fuzzy
translation of anything outside the seed stays with Claude. Candidates are a
starting point to validate with a careers adviser, never a determination.
"""

from __future__ import annotations

import re

from cpn.lmi.models import RoleCandidate, TranslationResult

CONFIDENCE_RANK = {"high": 0, "medium": 1, "low": 2}

SEED_DISCLAIMER = (
    "These candidates are a curated v0 seed: a starting point for you and a careers "
    "adviser to validate, not a determination. Translate any role outside the seed "
    "yourself, then ground and rank the occupations with the data tools."
)


def _aliases(row: dict[str, str]) -> list[str]:
    return [a.strip().lower() for a in row["aliases"].split(";") if a.strip()]


def _matches(query_lower: str, alias: str) -> bool:
    # Whole-word/phrase match, so short aliases ('me') do not match inside words.
    return re.search(rf"\b{re.escape(alias)}\b", query_lower) is not None


def translate(
    seed_rows: list[dict[str, str]],
    soc_by_code: dict[str, dict[str, str]],
    query: str,
) -> TranslationResult:
    """Match `query` against the seed and return curated civilian candidates."""
    q = query.lower()

    by_trade: dict[str, list[dict[str, str]]] = {}
    for row in seed_rows:
        by_trade.setdefault(row["trade_key"], []).append(row)

    matched_trades: list[str] = []
    candidates: list[RoleCandidate] = []
    seen: set[str] = set()
    for trade, rows in by_trade.items():
        aliases = {a for row in rows for a in _aliases(row)}
        if not any(_matches(q, a) for a in aliases):
            continue
        matched_trades.append(trade)
        for row in rows:
            soc = row["candidate_soc"]
            if soc in seen:
                continue
            seen.add(soc)
            candidates.append(
                RoleCandidate(
                    soc_code=soc,
                    title=soc_by_code.get(soc, {}).get("title", ""),
                    rationale=row["rationale"],
                    confidence=row["confidence"],
                    trade_key=trade,
                )
            )

    candidates.sort(key=lambda c: (CONFIDENCE_RANK.get(c.confidence, 9), c.soc_code))

    note = (
        SEED_DISCLAIMER
        if matched_trades
        else (
            f"No curated seed mapping matched {query!r}. Translate this role to candidate "
            "civilian occupations yourself, then ground and rank them with the data tools."
        )
    )
    return TranslationResult(
        query=query, matched_trades=matched_trades, candidates=candidates, note=note
    )
