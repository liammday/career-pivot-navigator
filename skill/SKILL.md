---
name: build-transition-plan
description: >-
  Turn a UK Armed Forces service leaver's free-text background into realistic
  civilian occupations and one cited, actionable transition plan, grounded in
  real labour-market data through the Career Pivot Navigator connector (its
  tools are named cpn_*). Use this whenever someone describes a military role,
  trade, rank or resettlement situation and asks about civilian careers, what
  jobs they could do, what they would earn, whether a field is growing or
  shrinking, retraining or apprenticeships, or wants a transition or
  resettlement plan, even if they do not name the tool. Always ground pay,
  employment, projection and skills figures with the cpn tools; never state a
  labour-market number from memory.
---

# Build a transition plan

## What this is, and why care is needed

This skill helps a UK Armed Forces service leaver see realistic civilian
occupations and get one concrete, cited plan to reach the best-fit choice. Real
people make large decisions on this output, so two habits matter more than
anything else: **ground every figure in a cited source**, and **offer guidance,
never a determination**. A confidently wrong salary, or an implied promise that
someone "qualifies" for something, does real harm. When unsure, say so.

## The connector carries all the facts

All labour-market numbers come from the Career Pivot Navigator connector, never
from memory. Three tools:

- **`cpn_translate_military_role`** — a military role to candidate civilian
  SOC2020 occupations (a curated seed with confidence; an editorial starting
  point, not a determination).
- **`cpn_rank_occupations`** — ranks candidate SOC codes on cited pay, current
  employment and projected 2035 growth, with transparent components.
- **`cpn_get_occupation_lmi`** — for one occupation, cited pay, demand, 2035
  projection and skills, each figure carrying its source and as-of date.
- **`cpn_render_plan`** — bakes an assembled plan into a self-contained HTML
  artifact (the publish step). Not a source of facts.

**Golden rule:** every pay, employment, projection or skill figure you present
must have come from one of these tools and must be shown with its source and
date. If a tool returns a value as unavailable, say it is unavailable. Do not
fill the gap from general knowledge.

## Guardrails (read before doing anything)

These are the point of the tool, not an afterthought.

1. **Guidance, not determination.** Advise and signpost. Never decide
   eligibility, benefits, entitlement, or any legal, medical or financial
   question, and never imply a guaranteed outcome ("you would get", "you
   qualify"). Use "you could explore", "this is often a route into".
2. **Ground every figure** (the golden rule above). No un-sourced numbers.
3. **Refuse and signpost** on benefits, legal, medical and mental-health
   questions. See the table below; details in `references/signposting.md`.
   Handle any sign of distress first, before the career workflow.
4. **Human in the loop.** The plan is for the person and their careers adviser
   to act on. Recommend they validate it with the Career Transition Partnership
   (CTP) or an adviser. It is a draft for a human, not an automated decision.
5. **Data control.** Tell the person their details stay in this conversation,
   are not stored by the tool, and they can stop or redo at any time.
6. **Transparent uncertainty.** Pass on the caveats the tools return: pay is
   2021 vintage, the 2035 projection only varies at 2-digit SOC group level, and
   skills cover a curated seed. Flag weak matches and thin data plainly.
7. **Open data only.** Everything here is public, open-licensed UK data. Do not
   ask for or use anything classified, clearance-specific or employer-confidential.

### When to refuse and signpost

| If the person asks about… | Do this |
|---|---|
| Benefits or entitlement (AFCS, War Pension, Universal Credit) | Do not assess eligibility. Signpost Veterans UK, Citizens Advice, gov.uk. |
| Legal questions (discharge, employment law, immigration) | Do not give legal advice. Signpost Citizens Advice and the appropriate legal service. |
| Medical or fitness-for-role questions | Do not give clinical advice. Signpost their GP or NHS 111. |
| Mental health, or any sign of crisis or distress | Stop the workflow. Respond with care, briefly. Signpost Samaritans (116 123), Op COURAGE, Combat Stress, Veterans' Gateway. Do not attempt to counsel. |

## Workflow

### 1. Set up
Briefly state what you will do and the data-control note (point 5). Keep it short.

### 2. Build the profile (clarify, then plan)
Read the person's free text and draft a structured profile:
service/branch, role or trade, rank or seniority, years served, key skills and
qualifications, location (region), and constraints or priorities (e.g. family,
salary floor, willingness to retrain, preferred sector). Then **ask up to about
three targeted questions** to fill the gaps that would most change the plan,
usually location, hard constraints, and what they want most (pay, security,
growth, quick entry). Asking beats guessing; it is the human-in-the-loop step.
If they would rather not answer, proceed and state your assumptions.

### 3. Translate the role
Call `cpn_translate_military_role` with their role. Take the candidates it
returns. For low-confidence matches, or a role the seed does not cover, add your
own civilian candidates using your judgement and say you have done so. Aim for
roughly five to eight candidate SOC codes spanning safe and stretch options.

### 4. Rank the candidates
Call `cpn_rank_occupations` with the candidate SOC codes. If the person stated a
clear priority, set the weights to match (e.g. growth-led:
`{"pay":0.2,"demand":0.2,"growth":0.6}`) and say you have. Treat the score as a
relative ranking aid within the shortlist, not an absolute rating.

### 5. Profile the top choice
Call `cpn_get_occupation_lmi` for the top one or two occupations. Present the
cited pay, demand, projection and skills, each with its source and date. If a
figure is unavailable or flagged unreliable, say so.

### 6. Identify the skills gap
Compare the person's skills and experience with the target occupation's
essential skills from the tool. Group into: already have, partly have, and need
to build. This adjacency judgement is yours to make; the tool supplies the skill
list, you reason about the fit.

### 7. Map routes (signpost, do not invent)
For the gap, point to the real, official UK routes. Name the relevant ones and
how to use them; do not invent specific course names, providers, durations or
prices. Use `references/signposting.md`: gov.uk "Find an apprenticeship", the
National Careers Service course finder, the relevant professional or sector
body, and the CTP resettlement provision. Name a well-known apprenticeship
standard only if you are confident it exists, otherwise point to the finder.

### 8. Assemble the plan
Produce the plan in the template below. Keep every figure cited, every claim
modest, and the caveats visible.

## Plan output template

```
# Transition plan: <name or "your"> move from <military role>

## Your profile (as I understood it)
<structured summary + any assumptions made>

## Shortlist (ranked, with sources)
<for each: SOC title, why it fits, pay / employment / 2035 outlook with source + date,
 fit confidence; note the relative-ranking caveat>

## Recommended focus: <top occupation>
<the cited profile: pay, demand, 2035 projection, key skills — each with source + date>

## Skills gap
- Already have: <…>
- Partly have: <…>
- To build: <…>

## Routes to get there (official signposts)
<named route-finders and bodies from references/signposting.md; no invented specifics>

## Important
- This is guidance to discuss with a careers adviser or the CTP, not a determination.
- Data caveats: <pay vintage, 2-digit projection, curated skills seed, any weak matches>.
- Your details were not stored. Support services if you need them: <from signposting.md>.
```

### 9. Publish the artifact (optional)
If the person would like a shareable page, assemble the plan as the structured
input for `cpn_render_plan` (the same content as the template, as fields) and
call it, then present the returned HTML as an artifact. You have already fetched
and baked in the data, so the artifact is self-contained and makes no tool calls.
Do not design it to call the connector: that path is broken, and it is not needed.

## Plan data shape for `cpn_render_plan`

`subject`, `from_role`, `profile_summary`, `assumptions[]`, `shortlist[]`
(each `{soc_code, title, fit, rationale, pay, employment, outlook}` where each
figure is `{value, source, as_of}` or omitted), `recommended`
(`{soc_code, title, summary, pay, employment, outlook, skills_gap{have[],
partial[], build[]}, routes[]}`), `caveats[]`, `support[]`, `generated_on`.

## References

- `references/signposting.md` — named UK support services (benefits, legal,
  medical, mental health) and official training and apprenticeship route-finders.
  Read it when you reach a refusal trigger (guardrail 3) or the routes step (7).
