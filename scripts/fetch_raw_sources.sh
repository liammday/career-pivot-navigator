#!/usr/bin/env bash
# Fetch the raw open-data sources into data/raw/ (gitignored).
#
# All sources are open: Open Government Licence v3.0 (ONS, Nomis, DfE) or
# CC BY 4.0 (ESCO, fetched live at runtime, not here). Re-run to refresh, then
# regenerate the derived CSVs with the build_*.py scripts.
#
# Usage: bash scripts/fetch_raw_sources.sh
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw

echo "1/3 Nomis SOC2020 codelist (NM_218_1 / SOC2020_FULL)"
curl -fSs -o data/raw/nomis_nm218_soc2020_codelist.json \
  "https://www.nomisweb.co.uk/api/v01/dataset/NM_218_1/SOC2020_FULL.def.sdmx.json"

echo "2/3 DfE Skills Imperative 2035 employment-by-occupation projections"
curl -fSs -o data/raw/dfe_si2035_employment_by_occupation.csv \
  "https://explore-education-statistics.service.gov.uk/data-catalogue/data-set/7c4f23df-1d18-4979-b8d2-1d48b53326f6/csv"

echo "3/3 ONS ASHE Table 14 (earnings by 4-digit SOC2020), 2021 provisional"
curl -fSs -o data/raw/ashe_table14_2021.zip \
  "https://www.ons.gov.uk/file?uri=/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/earningsandhoursworkedallemployeesashetable14/2021/ashetable142021provisionalsoc20.zip"
rm -rf data/raw/ashe14 && mkdir -p data/raw/ashe14
unzip -o -q data/raw/ashe_table14_2021.zip -d data/raw/ashe14

echo "done. Now run: uv run python scripts/build_soc2020.py && \\"
echo "                uv run python scripts/build_ashe_pay.py && \\"
echo "                uv run python scripts/build_projections.py && \\"
echo "                uv run python scripts/build_esco_crosswalk.py"
