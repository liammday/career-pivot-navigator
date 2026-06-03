# Data provenance

Every figure the server returns is traceable to one of the sources below. All
are open data: Open Government Licence v3.0 (OGL) or Creative Commons
Attribution 4.0 (CC BY 4.0). Nothing here is classified, employer-connected, or
clearance-specific.

Last fetched: 2026-06-03.

The committed `data/*.csv` files are derived from these sources by the
`scripts/build_*.py` scripts. Raw downloads live in `data/raw/` (gitignored);
re-fetch with `scripts/fetch_raw_sources.sh`.

| Data point | Source | Access | Licence | Vintage | Attribution string |
|---|---|---|---|---|---|
| SOC2020 occupation codes/titles | Nomis (ONS), NM_218_1 SOC2020_FULL codelist | live HTTPS GET, no key | OGL v3.0 | SOC2020 | Source: Office for National Statistics |
| Employment / demand | Nomis (ONS), Annual Population Survey, dataset NM_218_1 | live HTTPS GET, no key | OGL v3.0 | latest period (Jan 2025-Dec 2025 at build) | Source: Office for National Statistics |
| Pay (gross weekly + annual, median + mean) | ONS ASHE Table 14 (earnings by 4-digit SOC2020) | bulk download, parsed + shipped | OGL v3.0 | 2021 provisional | Source: Office for National Statistics |
| Employment projection to 2035 | DfE "Labour market and skills projections" (Skills Imperative 2035) via Explore Education Statistics | bulk download, parsed + shipped | OGL v3.0 | base 2021, horizon 2035 | Contains public sector information licensed under the Open Government Licence v3.0 |
| Skills per occupation | ESCO (European Commission) | live HTTPS GET, no key | CC BY 4.0 | ESCO v1.2.x | © European Union, ESCO, CC BY 4.0 |

## Curated taxonomy (editorial, not a measured source)

`military_seed.csv` maps common UK military trades to candidate civilian SOC2020
occupations. It is a **curated editorial v0 seed**, not data measured from a
source: hand-authored, carrying a per-candidate rationale and a curator
confidence (high/medium/low). The tool returns it as a starting point to
validate with a careers adviser, never as a determination, and the fuzzy
translation of roles outside the seed is left to the user's Claude. Every
candidate SOC code is checked to exist in `soc2020.csv`.

## Known limitations (surfaced to the user, never hidden)

- **Mixed vintages.** Pay is 2021, employment is the latest APS period, the
  projection is 2021 to 2035. Each figure carries its own as-of date.
- **Projection resolution is 2-digit SOC.** The DfE projection only varies at
  SOC sub-major (2-digit) group level; the 4-digit figures are that projection
  disaggregated by a fixed base-year share. Two unit groups in the same
  sub-major group share the same growth trajectory. The tool says so.
- **ASHE reliability.** Each pay figure carries the ONS coefficient-of-variation
  reliability band (precise / reasonable / use with caution / unreliable /
  suppressed). Suppressed estimates are returned as unavailable, never guessed.
- **Skills crosswalk is a curated v0 seed** (41 occupations, covering every
  occupation the military seed can suggest). Occupations outside it return
  employment, pay and projection but no skills, and say so.

## Note on LMI for All

The original plan used LMI for All as a single keyless API. It was verified on
2026-06-03 as still responding but officially discontinued by DfE (data frozen
end-2024, support ended October 2025), and its terms forbade storing API
responses. This stack replaces it with maintained, openly-licensed sources whose
licences permit storage and redistribution.
