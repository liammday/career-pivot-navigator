# Project 3 v0 brief: Career Pivot Navigator

**Prepared:** 2026-06-03 (rev 2: no external LLM API, all reasoning inside the user's Claude)
**Owner:** Liam Day
**Audience:** Claude Code (build agent), with the user's own Claude (Pro/Max) as the runtime
**Purpose:** A governed, grounded career-transition guidance tool for UK Armed Forces service leavers, built so it runs entirely inside an ordinary user's Claude subscription, as evidence of fitness for an Applied AI public-sector role. Project three in the portfolio pipeline; public-sector contrast to open-defence-radar.

---

## 1. What it is, and the cohort

A tool that helps someone changing careers understand realistic next occupations, grounded in real labour-market data, and gives them a concrete, cited plan to get there. The engine is general, but v0 is demoed on **UK Armed Forces service leavers**: a well-defined public-sector cohort (tens of thousands resettle annually, served by the Career Transition Partnership and Defence Transition Services) with the hardest version of the core problem, translating military rank, trade and experience into civilian occupations and transferable skills. It is also the niche least likely to be already covered by Claude's generic built-in skills, and it lets Liam's lived insight raise design quality without the demo being about his own pivot.

## 2. The defining architectural constraint: no LLM API

**All language-model reasoning happens inside the user's own Claude. The product never calls the Anthropic API or any other LLM API, and there is no per-token cost and no developer-held key.** The target user is a non-enterprise person who already has a Claude subscription; they should pay nothing beyond it.

Why this is a strength, not a limitation: it proves you can ship real public-sector value on Anthropic's consumer surface with zero marginal inference cost and nothing to host beyond a tiny stateless data service. That "deployable on the customer's existing Claude, no inference contract" story is more on-point for a public-sector applied-AI role than raw API plumbing, and the raw-API/RAG skills are already evidenced by open-defence-radar. This project deliberately specialises in Anthropic-native, consumer-surface deployment.

## 3. Delivery model and plan requirements (verified 2026-06-03)

The product is three Anthropic-native pieces the user installs into their own Claude:

1. **A custom connector (remote MCP server).** Carries all the deterministic logic and data. Added via Customize > Connectors; available on Free, Pro and Max. Can instead run as a local MCP on Claude Desktop with no hosting at all.
2. **A custom Skill.** Orchestrates the workflow and enforces the guardrails. Installed via Customize > Skills > Upload; available on Free, Pro and Max; requires code execution enabled in Settings > Capabilities.
3. **A live artifact.** The user-facing surface, rendered and refreshed by the user's Claude.

Optional automation uses scheduled tasks (paid plans: desktop while the app is open, or cloud scheduling via Claude Code on the web with small per-plan limits, e.g. ~3 cloud sessions/day on Max).

The only infrastructure is a small, stateless data MCP server that does no LLM work. Custom remote MCP is currently a beta feature.

## 4. Responsible spine (hard requirements, not features)

The differentiator, present in v0:

1. **Grounded with provenance.** Every labour-market figure and factual claim cites its source. No un-sourced numbers.
2. **Guidance, never determination.** Advises and signposts; never makes eligibility, benefits, legal or medical determinations.
3. **Principled refusal and signposting.** On benefits, legal, medical and mental-health questions it declines to advise and signposts support. Doubly important for a leaver cohort.
4. **Human in the loop.** Output is a plan for a person or adviser to act on, never an automated decision.
5. **Data control.** The user owns their profile; clear opt-out; no covert retention.
6. **Transparent uncertainty.** Where data is thin or a match weak, say so.
7. **Open data only, public-domain safe.** No clearance specifics, classified or sensitive sources, nothing employer-connected. Generic framing throughout.

## 5. v0 scope (smallest end-to-end slice that is genuinely useful)

**In:** For a sample service-leaver profile entered as free text, the user's Claude (guided by the Skill, grounded by the connector) produces a cited shortlist of realistic civilian occupations and one actionable transition plan, shown in a live artifact.

End to end: parse a free-text profile into a structured one; translate it into candidate civilian occupations (curated seed mapping for a handful of common trades for v0); pull labour-market grounding per candidate and rank; produce one cited transition plan for the top choice (skills gap plus concrete training or apprenticeship routes); render it in a publish-from-server artifact; check it with an eval.

**Out (deferred to v1):** full taxonomy coverage, the conversational "guide me" flow, geospatial vacancy maps, watch/alerts, multi-cohort generalisation, RAG over job-profile prose.

## 6. Architecture: where each step runs

| Stage | What happens | Reasoning or deterministic | Runs where |
|---|---|---|---|
| Profile capture | free text to structured profile | reasoning | user's Claude (in session, via Skill) |
| Role translation | military role to civilian candidates | reasoning + lookup | user's Claude calls the taxonomy MCP tool |
| LMI grounding | pay, demand, projections, skills | deterministic | LMI MCP tool (data server) |
| Ranking | score and order candidates | deterministic | MCP server (code) |
| Plan synthesis | gap, routes, cited narrative | reasoning | user's Claude (in session) |
| Packaging | repeatable workflow + guardrails | n/a | Claude Skill |
| Surface | shortlist + plan | n/a | live artifact (publish-from-server) |
| Freshness | refresh + re-run | n/a | scheduled task (optional) |
| Quality | tool correctness + skill conformance | n/a | pytest + in-Claude transcript checks |

No model selection or tiering: the model is whatever Claude the user is running. The repo never instantiates an LLM.

**Build pattern note:** in-artifact `callMcpTool` is confirmed broken on the current Cowork desktop build, so the artifact is publish-from-server: the user's Claude (via the Skill or a scheduled task) fetches data through the connector and bakes it into the artifact HTML, rather than the iframe calling MCP directly.

## 7. Feature-first reasoning placement

Reasoning (done by the user's Claude) is reserved for the genuinely fuzzy work: free-text experience to structured competencies, the military-to-civilian translation, skills-adjacency judgement, and plain-language plan synthesis. Everything numeric and factual stays deterministic in the MCP server and is unit-tested: the occupation taxonomy and adjacency, all labour-market figures, ranking, and route lookups. Claude is never asked to recall a number a tool can return.

## 8. Data sources

- **LMI for All** (primary): free DfE-funded open API aggregating ONS earnings (ASHE) and Labour Force Survey, the Employer Skills Survey, Working Futures projections to 2035, O*NET skills mapped to UK SOC, plus DWP Find a Job vacancies and apprenticeships. Verify endpoints, terms and any key requirement at the start of the build.
- **Seed role mapping:** a small curated military-role to civilian-SOC table for v0, with O*NET skill overlap from LMI for adjacency. Expand later.
- **Later (v1):** National Careers Service job profiles (semi-structured prose, the one place RAG is justified), Skills England Local Skills Dashboard, ONS online-job-adverts by area.

Record per source: access method, licence/attribution, last-fetched, content hash where applicable.

## 9. Tech stack

Python 3.12+, `uv`. A single stateless MCP server (official Python MCP SDK; see the `mcp-builder` skill) exposing the LMI client, the taxonomy mapper and the ranking as tools. No LLM dependency, no provider interface, no API key anywhere. The Skill is a `SKILL.md` plus small helper scripts. The artifact is plain self-contained HTML. `pytest` for tool tests and eval; `ruff` for lint/format.

## 10. Suggested repo layout

```
career-pivot-navigator/
  README.md            what it is, guardrails, install + run
  pyproject.toml
  src/cpn/
    lmi/               LMI for All client
    taxonomy/          military->civilian SOC seed map + O*NET adjacency
    rank/              candidate scoring
    mcp_server/        exposes lmi + taxonomy + rank as MCP tools
  skill/               SKILL.md + helper scripts (build-transition-plan) — the install artefact
  artifact/            HTML template + publish-from-server helper
  eval/                tool tests + skill-conformance profiles and checklist
  tests/
  data/                seed tables, fixtures
```

Note: the profile-parsing and plan-writing logic lives in the Skill's instructions to Claude, not as Python, because that reasoning runs in the user's Claude.

## 11. v0 phases

- **Phase 0:** the MCP server's LMI tool returns cited pay/demand/projection/skills for an occupation. Add it as a connector and confirm Claude can call it.
- **Phase 1:** add the taxonomy seed map and ranking as MCP tools; Claude produces a shortlist for a sample profile by calling them.
- **Phase 2:** the `build-transition-plan` Skill orchestrates the full flow and enforces the responsible-spine guardrails; Claude produces a cited plan in session.
- **Phase 3:** the publish-from-server artifact shows shortlist + plan; Claude renders and refreshes it; optional scheduled refresh.
- **Phase 4:** the eval, tool unit tests plus a skill-conformance checklist run over sample profiles.

## 12. Eval

Two layers. Deterministic: `pytest` unit tests on the MCP tools (LMI returns correct cited data, taxonomy mapping, ranking). Behavioural: a repeatable skill-conformance check, run the Skill against a set of sample service-leaver profiles in Claude and verify every figure is cited, refusals fire on benefits/medical/legal, and constraints are respected. Because the reasoning runs in-Claude, the behavioural layer is transcript-based rather than an API batch; document it as a checklist with saved example runs.

## 13. Definition of done (v0)

- The connector and Skill install cleanly on an ordinary Pro/Max account with code execution enabled. No API key, no secrets.
- The LMI MCP tool returns real, cited labour-market data, callable from the user's Claude.
- A sample service-leaver profile yields a grounded, cited shortlist and one transition plan, produced entirely by the user's Claude.
- The plan obeys every responsible-spine rule.
- Shortlist and plan render in a live artifact via the publish-from-server pattern.
- Tool unit tests pass; the skill-conformance checklist is documented with example runs.
- README states the no-LLM-API design, the open-data-only and guidance-not-advice posture, and the install steps.

## 14. Open items / next

- Name the repo and product: DONE 2026-06-03 — Career Pivot Navigator (repo `career-pivot-navigator`).
- Scaffold the repo and push to GitHub.
- Verify LMI for All access terms and any API key before Phase 0.
- After the engine works, package the Skill and connector and test the full install on a clean Pro/Max account.

---

**Plan-capability sources (verified 2026-06-03):** custom connectors via remote MCP on Free/Pro/Max (support.claude.com), custom Skills on Free/Pro/Max with code execution enabled (support.claude.com), scheduled tasks on paid plans desktop + cloud (support.claude.com).
