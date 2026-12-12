# ZIP lookup handoff — 2026-12-12

## Completed outside Codex

Inspected the hosted and local code. The hosted branch of initQuestionBank hides the ZIP input; lookupZip calls /api/civics/zip, which only the Python launcher serves. The static build already emits officials/STATE.json, so district mapping can be separate from current member names.

Added zip_districts.py and tests/test_zip_districts.py on this branch. Four synthetic fixture tests passed in a separate Python environment. Run from repository root: python -m unittest discover -s tests -p test_zip_districts.py. The converter is not yet integrated or production-validated.

## Selected candidate approach

Use the Census national congressional district / ZIP Code Tabulation Area (ZCTA) relationship file to generate a static JSON index. Source documentation:
- https://www.census.gov/geographies/reference-files/time-series/geo/relationship-files.2020.html (119th relationship files, national CD to ZCTA)
- https://www2.census.gov/geo/docs/maps-data/data/rel2020/cd-sld/tab20_cd11920_zcta520_natl.txt
- https://www.census.gov/programs-surveys/geography/technical-documentation/records-layout/2020-CD-SLD-record-layout.html
- https://www.census.gov/programs-surveys/geography/guidance/geo-areas/zctas.html
- https://www.house.gov/representatives/find-your-representative

ZCTAs approximate ZIP service areas, do not cover every current USPS ZIP code, and are not proof of a resident's district. Keep every positive-land candidate rather than picking the largest overlap; distinguish suggested versus confirmed. The converter intentionally mirrors the current 50-state application scope; do not silently map DC or territories to voting members. Provide official lookup/manual fallback. Census data is a candidate source, not an official address-level result.

Use 119th boundaries with currently seated 119th members; explicitly plan transition to 120th boundaries and officeholders January 3, 2027 at noon Eastern. Verify the new national file and actual effective boundaries before switching. Never combine a future district map with current member data. A 120th parser path is provisional until verified with real file.

## Remaining Codex task (one focused batch)

1. Inspect current upstream, then integrate the converter and test from this branch (cherry-pick or merge as appropriate, preserving user changes). Follow AGENTS.md and ROADMAP.md.
2. Download actual Census file in a network-enabled environment and inspect header and rows. Example: python zip_districts.py tab20_cd11920_zcta520_natl.txt zip-districts.json --congress 119. Verify real coverage, district counts, output size, data license/provenance, candidate results against official lookup. The 30,000 minimum in the converter is a preliminary sanity threshold, not a coverage guarantee. Adjust if evidence requires it. Add source URL/vintage and a checksum to the published artifact or manifest. Prefer a pinned, reviewed generated dataset or cached last-known-good data rather than downloading on every six-hour refresh. No paid backend.
3. Integrate static JSON into the existing build and load it lazily on ZIP lookup. Keep ZIP strings (leading zeros); no user ZIP transmitted to a new provider. Preserve local Python lookup. Reuse existing state/district and officials data flow. Display suggested district and current representative, explicit confirmation and House.gov link; list all candidates for split ZIPs, and manual selection always. Never guess, never imply ZIP is address verification, and do not overwrite a prior confirmed answer on a failed lookup.
4. Remove hardcoded default location for new users; preserve real saved profiles. Test both exams and answers, state/district changes, mobile, light/dark, no match, invalid input, stale/vacant office, network failure, and existing local launcher. Test January 2027 rollover strategy. Do not broaden into speech or interviews in this batch.
5. Update docs and roadmap; run regression tests and report deployment separately.

## Blockers and decisions

The web tool could locate the official download link but could not open the large raw file; the local container has no external DNS/network access. No real dataset was downloaded, no generated JSON is committed, and no production code or deployment was altered. Synthetic tests only. Do not mark update 3.1 complete until integration and verification.

## Feedback next (not part of ZIP coding batch)

The existing feedback.js already supports a Formspree public form ID, currently blank. Official pricing checked December 12, 2026: free plan starts at 50 submissions/month, up to two notification addresses and 30-day dashboard history. https://formspree.io/plans/ and https://help.formspree.io/articles/account-management/account-limits. The owner must approve provider, create a free form, verify recipient inbox and share only its public form ID. Then configure the existing integration, update privacy notice and verify synthetic delivery to inbox/dashboard. Keep draft fallback if not configured. No need to rebuild feedback UI.
