---
name: verify-pages
description: Verify ReadySetCitizen build assets, Pages deployment and public study flows after a release.
---
Read AGENTS.md and ROADMAP.md. Run from the repository root with Python Playwright and Chromium installed. Use the exact tested revision. Do not push as part of verification.

1. Run `python3 build.py` and review per-source failures. Compare googleb26fcfab3acff630.html against its copy under _site. A partial update must be reported separately.
2. Serve _site locally on a free loopback port. Set TEST_URL to that origin with a trailing slash. Run tests/site.py, tests/officials.py and tests/review.py with Python. Run tests/feedback.py and tests/speech_baseline.py locally. Never submit real feedback.
3. After an authorized release, find the matching run with `gh run list --commit "$(git rev-parse HEAD)"` and check its conclusion and deploy step. Check for a newer production commit before comparing bytes.
4. Run `TEST_URL=https://readysetcitizen.github.io/ python3 tests/site.py` in a clean browser context. Compare deployed HTML with _site/index.html and inspect published officials JSON for errors and dates. Retry stale responses after propagation. Report the commit, Actions result, actual HTTP checks and any unavailable services separately. Never infer indexing from HTTP success.
