"""Deterministic ranking of candidate occupations.

Transparent and sourced: each candidate is scored on three signals taken from
the cited data (median annual pay, current employment level, projected 2035
growth), each min-max normalised across the shortlist, combined by documented
weights. Missing signals are dropped and the remaining weights renormalised, so
a gap never silently counts as zero. Skills fit and personal circumstances are
deliberately left to the user's Claude and a careers adviser.
"""

from __future__ import annotations

from cpn.lmi.models import RankedOccupation, RankResult

DEFAULT_WEIGHTS: dict[str, float] = {"pay": 0.4, "demand": 0.2, "growth": 0.4}

# Score component -> the raw input field that feeds it.
_FIELDS: dict[str, str] = {"pay": "pay", "demand": "employment", "growth": "growth"}

RANKING_NOTE = (
    "Scores are relative within this shortlist only: each signal is min-max normalised "
    "across the candidates, so this is a ranking aid, not an absolute rating. Skills fit "
    "and personal circumstances are for you and a careers adviser to weigh."
)


def rank(items: list[dict], weights: dict[str, float] | None = None) -> RankResult:
    """Rank `items` (dicts with soc_code, title, pay, employment, growth)."""
    w = {**DEFAULT_WEIGHTS, **(weights or {})}

    ranges: dict[str, tuple[float, float] | None] = {}
    for comp, field in _FIELDS.items():
        values = [it[field] for it in items if it.get(field) is not None]
        ranges[comp] = (min(values), max(values)) if values else None

    scored = []
    for it in items:
        components: dict[str, float | None] = {}
        for comp, field in _FIELDS.items():
            value, rng = it.get(field), ranges[comp]
            if value is None or rng is None:
                components[comp] = None
                continue
            lo, hi = rng
            components[comp] = 1.0 if hi == lo else (value - lo) / (hi - lo)

        present = [(comp, val) for comp, val in components.items() if val is not None]
        weight_sum = sum(w[comp] for comp, _ in present)
        if present and weight_sum > 0:
            score = sum(w[comp] * val for comp, val in present) / weight_sum
            note = None
        else:
            score = 0.0
            note = "Insufficient data to score this occupation."

        scored.append(
            {
                "soc_code": it["soc_code"],
                "title": it.get("title", ""),
                "score": score,
                "components": components,
                "inputs": {f: it.get(f) for f in ("pay", "employment", "growth")},
                "citations": it.get("citations", []),
                "note": note,
            }
        )

    scored.sort(key=lambda r: (-r["score"], r["soc_code"]))
    ranked = [RankedOccupation(rank=i + 1, **row) for i, row in enumerate(scored)]
    return RankResult(weights=w, ranked=ranked, note=RANKING_NOTE)
