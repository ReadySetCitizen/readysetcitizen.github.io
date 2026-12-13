# Hosted ZIP lookup (update 3.1)

The public site now loads a same-origin national ZIP-area candidate index only on request. No ZIP is sent to a new service. The existing local launcher still calls its existing House.gov endpoint. The learner explicitly chooses a district even if only one candidate appears. The official House address lookup and manual state/district controls remain available; lookup failures do not change the saved district. The selected ZIP is stored in the existing profile locally. No home address is collected.

Source: Census 119th congressional district / 2020 ZIP Code Tabulation Area relationship file. See https://www.census.gov/geographies/reference-files/time-series/geo/relationship-files.2020.html and https://www.census.gov/programs-surveys/geography/technical-documentation/records-layout/2020-CD-SLD-record-layout.html. ZCTAs approximate ZIP codes; candidates are not proof of a residence's district. The current app covers 50 states, not DC or territories. The converter checks 30,000+ ZIP areas and all 435 districts against the app's apportionment. The static artifact includes source URL, Congress, source SHA-256 and expiry. A build downloads the source when no cached copy is present. Failure leaves the existing practice site usable with manual selection.

The 119th map expires at noon Eastern January 3, 2027. Do not enable the 120th until real boundary data, district counts and newly seated member sources are verified. Update the browser guard and generator together. At expiry the lookup fails closed; manual selection remains possible. Cached officeholder freshness and incumbent turnover need separate review.

## Validation

Actions run [49073699439](https://github.com/ReadySetCitizen/readysetcitizen.github.io/actions/runs/49073699439) passed all six converter tests, the Chromium fixture and actual Census download/coverage check. The generated index contains 33,585 ZIP areas, all 435 districts, and 626,047 bytes. Source SHA-256: `57fad59f65af5179ddd18dcfb8f72482dc0cf04fe26e2b9b2b34c51c04405f77`. The separate Pages workflow cache change was made after that tested commit; review its CI independently. Real address samples, mobile/theme and local launcher tests remain outstanding.


- Run `python -m unittest discover -s tests -p test_zip_districts.py`.
- For real data, run `python -c "from pathlib import Path; from zip_districts import prepare_site; prepare_site(Path('_site/zip-districts.json'))"` before expiry. Inspect coverage and sample candidate ZIPs against House.gov, including split ZIPs and at-large districts. Do not describe coverage as verified until this succeeds.
- Run `python tests/zip_lookup.py` with Playwright Chromium installed. The fixture serves no private data and makes no external calls. It checks explicit confirmation, both exams, manual fallback, invalid and leading-zero ZIPs, and persistence.
- Run the existing full regression suite and live static / Windows smoke tests before merging or marking complete.

This branch does not implement required onboarding (3.2), remove legacy CA-39 profile defaults, or deploy to production. The default ZIP was removed. Existing progress keys and backup format remain unchanged. New-user blank location and explicit setup are deferred to the next gated change so existing study flows continue during review.
