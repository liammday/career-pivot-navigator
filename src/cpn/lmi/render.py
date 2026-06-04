"""Render a TransitionPlan into one self-contained, inert HTML artifact.

Deterministic: JSON in, HTML out. The output has inline styles only, no scripts,
no external resources and no callbacks, so it is safe to bake into an artifact
that makes no MCP or network calls (the confirmed build pattern). All
interpolated text is HTML-escaped, because the profile is user input.
"""

from __future__ import annotations

from html import escape

from cpn.lmi.models import CitedValue, ShortlistItem, TransitionPlan

GUIDANCE_BANNER = (
    "This is labour-market guidance, not a determination. It does not decide "
    "eligibility, benefits or any legal, medical or financial question. Discuss it "
    "with a careers adviser or the Career Transition Partnership."
)

_STYLE = """
:root { color-scheme: light dark; }
* { box-sizing: border-box; }
body { font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
  line-height: 1.5; margin: 0; padding: 1.5rem; max-width: 52rem; }
h1 { font-size: 1.5rem; margin: 0.5rem 0 1rem; }
h2 { font-size: 1.15rem; margin: 1.5rem 0 0.5rem; border-bottom: 1px solid #ccc; padding-bottom: 0.25rem; }
.banner { background: #fff3cd; border: 1px solid #e0c97f; color: #5b4b14;
  padding: 0.75rem 1rem; border-radius: 6px; font-size: 0.95rem; }
table { width: 100%; border-collapse: collapse; margin: 0.5rem 0; font-size: 0.95rem; }
th, td { text-align: left; vertical-align: top; padding: 0.4rem 0.5rem; border-bottom: 1px solid #ddd; }
th { font-weight: 600; }
.src { color: #666; font-size: 0.8em; display: block; }
.fit { font-size: 0.8em; color: #444; text-transform: uppercase; letter-spacing: 0.03em; }
ul { margin: 0.25rem 0 0.5rem 1.2rem; padding: 0; }
.cols { display: grid; grid-template-columns: repeat(auto-fit, minmax(12rem, 1fr)); gap: 0.5rem 1.5rem; }
footer { margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #ccc; color: #555; font-size: 0.9rem; }
.muted { color: #666; }
""".strip()


def _e(text: object) -> str:
    return escape(str(text))


def _cited(value: CitedValue | None) -> str:
    if value is None:
        return '<span class="muted">not available</span>'
    return f'{_e(value.value)}<span class="src">{_e(value.source)}, {_e(value.as_of)}</span>'


def _list(items: list[str]) -> str:
    if not items:
        return '<p class="muted">None noted.</p>'
    return "<ul>" + "".join(f"<li>{_e(i)}</li>" for i in items) + "</ul>"


def _shortlist_rows(items: list[ShortlistItem]) -> str:
    rows = []
    for it in items:
        rows.append(
            "<tr>"
            f"<td><strong>{_e(it.title)}</strong> ({_e(it.soc_code)})"
            f'<span class="fit">{_e(it.fit)} fit</span><br><span class="muted">{_e(it.rationale)}</span></td>'
            f"<td>{_cited(it.pay)}</td>"
            f"<td>{_cited(it.employment)}</td>"
            f"<td>{_cited(it.outlook)}</td>"
            "</tr>"
        )
    return "".join(rows)


def render_plan(plan: TransitionPlan) -> str:
    """Render `plan` to a complete, self-contained HTML document."""
    rec = plan.recommended
    sections = [
        f'<div class="banner">{_e(GUIDANCE_BANNER)}</div>',
        f"<h1>Transition plan: {_e(plan.subject)} move from {_e(plan.from_role)}</h1>",
        "<h2>Your profile</h2>",
        f"<p>{_e(plan.profile_summary)}</p>",
        "<p class='muted'>Assumptions I made:</p>" + _list(plan.assumptions)
        if plan.assumptions
        else "",
        "<h2>Shortlist</h2>",
        "<table><thead><tr><th>Occupation</th><th>Pay</th><th>Employment</th>"
        f"<th>Outlook to 2035</th></tr></thead><tbody>{_shortlist_rows(plan.shortlist)}</tbody></table>",
        f"<h2>Recommended focus: {_e(rec.title)} ({_e(rec.soc_code)})</h2>",
        f"<p>{_e(rec.summary)}</p>",
        '<div class="cols">'
        f"<div><strong>Pay</strong><br>{_cited(rec.pay)}</div>"
        f"<div><strong>Employment</strong><br>{_cited(rec.employment)}</div>"
        f"<div><strong>Outlook</strong><br>{_cited(rec.outlook)}</div></div>",
        "<h2>Skills gap</h2>",
        f"<p><strong>Already have</strong></p>{_list(rec.skills_gap.have)}",
        f"<p><strong>Partly have</strong></p>{_list(rec.skills_gap.partial)}",
        f"<p><strong>To build</strong></p>{_list(rec.skills_gap.build)}",
        "<h2>Routes to get there</h2>",
        _list(rec.routes),
        "<h2>Important</h2>",
        _list(plan.caveats),
        "<footer>"
        f"<p><strong>Support if you need it:</strong></p>{_list(plan.support)}"
        f'<p class="muted">Generated {_e(plan.generated_on)}. Guidance only, not a determination. '
        "Your details were not stored.</p></footer>",
    ]
    body = "\n".join(s for s in sections if s)
    return (
        "<!doctype html>\n"
        '<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Transition plan: {_e(plan.from_role)}</title>"
        f"<style>{_STYLE}</style></head>"
        f"<body><main>{body}</main></body></html>"
    )
