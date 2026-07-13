# Career Pivot Navigator

A governed, grounded career-transition guidance tool. It translates a person's
experience into realistic civilian occupations grounded in real UK labour-market
data, then helps produce one cited transition plan. The engine is general; v0 is
demoed on UK Armed Forces service leavers.

This repository is the deterministic data and logic layer, shipped as a local
MCP server. v0 is feature-complete: four tools that translate a military role
into civilian occupations, ground them in cited labour-market data, rank them,
and render one cited transition plan, plus a Claude Skill that orchestrates the
flow and enforces the responsible-spine guardrails.

Part of [Liam Day's](https://www.liamday.co.uk) applied-AI portfolio. Case
study: <https://www.liamday.co.uk/projects/career-pivot-navigator/>

## The defining constraint: no LLM API

All language-model reasoning happens inside the **end user's own Claude**, never
via an API key held by this code. This repository instantiates no model, depends
on no LLM SDK, and needs no API key. The product ships as three Anthropic-native
pieces a user installs into their own Claude:

1. a deterministic **MCP server** (this repo) carrying the data and logic;
2. a **Claude Skill** carrying the workflow and guardrails (later phase);
3. a **live artifact** rendered by the user's Claude (later phase).

The split is deliberate: the fuzzy work (reading a free-text profile, military
to civilian translation, skills-adjacency judgement, plan prose) is done by the
user's Claude. Everything numeric and factual stays here, deterministic and unit
tested. Claude is never asked to recall a number a tool can return.

## Responsible spine

Built in, not bolted on:

- **Grounded with provenance.** Every figure carries its source, licence and
  as-of date. No un-sourced numbers.
- **Guidance, never determination.** The output is guidance for a person or
  adviser. It decides no eligibility, benefit, legal, medical or financial question.
- **Transparent uncertainty.** Suppressed or unreliable estimates are returned
  as unavailable with a note, never guessed. Pay carries the ONS reliability
  band; the 2035 projection states its 2-digit resolution limit.
- **Open data only.** Every source is Open Government Licence v3.0 or CC BY 4.0,
  with attribution. Nothing classified, employer-connected or clearance-specific.
- **Human in the loop, data control.** The user owns their profile; the server
  is stateless and retains nothing.

## What the server provides

**`cpn_get_occupation_lmi`** (Phase 0) takes a SOC2020 code (e.g. `2231`) or a
free-text title (e.g. `electrician`) and returns a fully cited profile:

| Data point | Source | Licence |
|---|---|---|
| Pay (gross weekly + annual, median + mean) | ONS ASHE Table 14 | OGL v3.0 |
| Demand (current UK employment) | ONS APS via Nomis API (live) | OGL v3.0 |
| Projection to 2035 (+ direction) | DfE Skills Imperative 2035 | OGL v3.0 |
| Skills (essential + optional) | ESCO API (live) | CC BY 4.0 |

Pay and the projection are shipped as derived CSVs; employment and skills are
fetched live from keyless APIs. A title resolves to the closest SOC2020 unit
group, with alternatives returned for disambiguation. See
[data/PROVENANCE.md](data/PROVENANCE.md) for full source provenance and the note
on why this replaced the discontinued LMI for All API.

**`cpn_translate_military_role`** (Phase 1) maps a free-text UK military role
(e.g. `REME vehicle mechanic`) to candidate civilian SOC2020 occupations from a
curated seed, each with a rationale and a curator confidence. It is an editorial
starting point to validate with a careers adviser, not a determination; roles
outside the seed are translated by the user's Claude.

**`cpn_rank_occupations`** (Phase 1) ranks candidate SOC codes on cited pay,
demand and 2035 growth, with transparent min-max components and optional weights.
Skills fit and personal circumstances are left to the user's Claude. Together the
three tools let Claude turn a service-leaver profile into a grounded, ranked
shortlist: translate the role, rank the candidates, profile the top choice.

**`cpn_render_plan`** (Phase 3) bakes an assembled plan into one self-contained
HTML artifact. This is the publish-from-server pattern: the data is baked into
the HTML, which carries inline styles only and makes no MCP or network calls
(in-iframe `callMcpTool` is broken on the current build). All text is escaped and
the guidance banner, citations, caveats and signposting are always rendered. See
`artifact/examples/` for a rendered sample.

## Install and run

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                      # create the environment
uv run cpn-mcp               # run the MCP server over stdio (local hosting)
uv run pytest -m "not live"  # fast offline test suite
uv run pytest -m live        # end-to-end tests against the real ONS and ESCO APIs
uv run ruff check .          # lint
```

### Regenerate the data

The committed CSVs in `src/cpn/lmi/data/` are derived from open sources and
reproducible:

```bash
bash scripts/fetch_raw_sources.sh          # download raw OGL sources to data/raw/
uv run python scripts/build_soc2020.py
uv run python scripts/build_ashe_pay.py
uv run python scripts/build_projections.py
uv run python scripts/build_esco_crosswalk.py
```

### Use it in Claude (local MCP)

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "cpn": {
      "command": "uv",
      "args": ["run", "--directory", "/absolute/path/to/career-pivot-navigator", "cpn-mcp"]
    }
  }
}
```

Then install the Skill so Claude drives the connector through the right
workflow and guardrails: in Claude, go to Customize > Skills > Upload and add
`skill/` (the `build-transition-plan` Skill). The connector supplies the cited
data; the Skill supplies the workflow and the responsible-spine rules.

## Roadmap

- **Phase 0 (done):** the cited occupation LMI tool, with tests.
- **Phase 1 (done):** military-to-civilian SOC seed map and candidate ranking as
  tools; Claude can produce a grounded, ranked shortlist for a profile.
- **Phase 2 (done):** the `build-transition-plan` Skill (`skill/`) orchestrating
  the flow in the user's Claude and enforcing the responsible-spine guardrails;
  see `skill/examples/` for a worked run.
- **Phase 3 (done):** `cpn_render_plan` bakes the shortlist and plan into a
  self-contained HTML artifact (`artifact/examples/` has a sample); the artifact
  makes no MCP or network calls.
- **Phase 4 (done):** the eval ([eval/](eval/)): the tool tests mapped to the
  responsible-spine guarantees, plus a transcript-based skill-conformance
  checklist with saved runs.

v0 is feature-complete against the plan's definition of done (see
[eval/README.md](eval/README.md)). See [V0-PLAN.md](V0-PLAN.md) for the full brief.

## Licence

Code: MIT. Data: redistributed under the Open Government Licence v3.0 (ONS, DfE)
and CC BY 4.0 (ESCO); see [data/PROVENANCE.md](data/PROVENANCE.md) for attribution.

<!-- wiki-migrate:documentation-pointer -->
## Documentation

Narrative and process docs live in the [wiki](https://github.com/liammday/career-pivot-navigator/wiki), not in this repo tree. New runbooks, design notes, and retrospectives belong there, not in docs/, comms/, or notes/ here.
<!-- /wiki-migrate:documentation-pointer -->
