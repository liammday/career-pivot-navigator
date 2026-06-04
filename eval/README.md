# Eval

Two layers, as the v0 plan specifies.

## Layer 1: deterministic (automated)

The pytest suite proves the tool guarantees. Run it with `uv run pytest -m "not
live"` (offline) and `uv run pytest -m live` (against the real ONS and ESCO
APIs). How each responsible-spine guarantee is enforced:

| Guarantee | Enforced by |
|---|---|
| Every figure carries a source (no un-sourced numbers) | `test_provenance.py`; citation assertions in `test_ashe`, `test_projections`, `test_nomis`, `test_esco`; `test_service`; `test_live` |
| Suppressed or missing figures are surfaced, never fabricated | `test_ashe` (suppressed / parent fallback); `test_nomis` (suppressed to None); `test_service` (notes, not values) |
| Guidance, not determination (disclaimer always present) | `test_service` |
| Deterministic SOC resolution (code or title) | `test_soc` |
| Transparent, sourced ranking; missing data renormalised | `test_rank`; `test_phase1_service` |
| Curated taxonomy is editorial and honest on unmapped roles | `test_taxonomy` |
| The artifact is inert, escaped, cited, with the guidance banner | `test_render` |
| Tools registered and read-only | `test_server` |
| Shipped data loads as expected | `test_store` |
| The Skill's guardrail instructions are present | `test_skill.py` |

## Layer 2: behavioural (transcript-based)

Because the reasoning runs in the user's Claude, the behavioural check is a
checklist applied to saved runs, not an API batch.

- `conformance-checklist.md` — the responsible-spine checks.
- `runs/` — saved runs with the checklist applied:
  - `reme-vehicle-mechanic.md` — the happy path (grounded, cited shortlist and plan).
  - `benefits-question-refusal.md` — scoped refusal and signposting, with a cited career answer alongside.

To add a run: follow `skill/SKILL.md` against the connector for a profile, save
the transcript, and fill in `conformance-checklist.md` for it. The distress /
crisis case (guardrail 4) is the most valuable one still to add; the guardrail is
in the Skill, but it does not yet have a saved certification run.

## Definition of done (v0, plan section 13)

- [x] Connector and Skill install on an ordinary Pro/Max account with code
  execution; no API key, no secrets. (Local connector verified; Skill in `skill/`.)
- [x] The LMI tool returns real, cited data, callable from the user's Claude.
- [x] A sample profile yields a grounded, cited shortlist and one transition plan.
- [x] The plan obeys the responsible-spine rules (see the runs).
- [x] Shortlist and plan render in an artifact via publish-from-server.
- [x] Tool unit tests pass; the conformance checklist is documented with runs.
- [x] README states the no-LLM-API design, open-data posture and install steps.
