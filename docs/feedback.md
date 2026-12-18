# Native private bug reports

Owner request: no Google Forms, no redirect to an external survey, no category or email fields. Keep one native bottom-right Report a bug button, one description, and Send. The owner's personal email must never be exposed. Private inbox is sufficient; email notification is optional later.

## Active infrastructure (free plan)

Cloudflare Workers Free + D1 Free + Turnstile Free, with the existing website remaining on GitHub Pages. No paid plan, billing upgrade, metered overages, or card-backed paid service. Current vendor documents 100,000 Worker requests/day, 100,000 D1 rows written/day, 5 GB total storage and 10 databases on free plan; quota exhaustion stops requests/writes rather than creating free-plan overage charges. Limits reset daily; archive and delete reviewed records to manage storage. No promise of unlimited capacity. Turnstile Free supports unlimited challenges. Keep reporting separate from core study: if the endpoint is down, preserve the draft and explain that delivery failed.

Sources checked 2026-12-12:
- https://developers.cloudflare.com/workers/platform/limits/
- https://developers.cloudflare.com/d1/platform/pricing/
- https://developers.cloudflare.com/d1/reference/faq/
- https://developers.cloudflare.com/turnstile/plans/
- https://developers.cloudflare.com/turnstile/get-started/server-side-validation/
- https://developers.cloudflare.com/d1/get-started/

## Setup reference (completed)

1. Create a free Cloudflare account (remain on Workers Free). No custom domain or migration needed.
2. In the Cloudflare dashboard, create D1 database readysetcitizen-bugs. Run bug-report/schema.sql in its Console. Keep it private.
3. Create a Worker readysetcitizen-bugs with bug-report/worker.mjs as its module code. Bind the D1 database under DB.
4. Create a free Turnstile widget for readysetcitizen.github.io. Use its public site key in feedback.js; store its secret only in the Worker secret binding TURNSTILE_SECRET. Never put the secret in GitHub or chat. The native dialog is enabled on the production origin after configuration.
5. Share the public Worker URL (ending /report) and public Turnstile site key only. Set endpoint and siteKey in feedback.js. Update About/privacy to describe Cloudflare processing and submission contents. No user name, email, ZIP, IP stored by this application, browser history, progress, transcripts or audio. Cloudflare may process network metadata.
6. Test local mock cases, real anonymous browser submission and dashboard receipt. Check mobile, dark/light, keyboard, spam rejection, unavailable endpoint, retry, and legacy clipboard fallback. Offline tests now cover the native endpoint, verification, error/retry, confirmation, and responsive dialog. Real-device coverage remains limited.
7. Review private reports via D1 console: SELECT id, created_at, section, message, status FROM bug_reports ORDER BY created_at DESC LIMIT 100; mark handled reports by ID; export/archive as needed. Do not add a public read endpoint.

## Release verification

Production Pages run 49072183499 succeeded. PRs #1–#4 implemented the private reporting system, clear delivery confirmation, content-hashed JavaScript assets and corrected Turnstile explicit onload initialization. The earlier simulated API missed the async/ready incompatibility; the regression test now reproduces that exception and checks widget creation. The owner confirmed a successful live report and matching D1 row on 2026-12-13 UTC. The report text and ID are not copied into the repository. Cloudflare dashboard access remains with the owner. Do not expose a read endpoint or store secrets in GitHub. No paid services were introduced. Further real-device/browser testing and monitoring are maintenance tasks.

## Abuse protection upgrade (deployed and verified)

After successful Turnstile validation, enforce one accepted report per rolling 2 minutes and 20 per rolling 24 hours per Cloudflare-observed IP, and reject duplicate normalized messages from the same IP within 10 minutes. Limits are shared by users behind the same IP and do not block every distributed attack. The separate `bug_report_limits` ledger uses HMAC fingerprints domain-separated with the existing Worker secret; no raw IP or duplicate report text is stored there. Rotating the secret resets effective limits. Entries older than 24 hours are pruned on each verified submission; if there is no traffic, they remain until the next such submission or owner cleanup. Deleting a report does not remove its quota entry. No new third-party services or paid features.

On December 17, 2026, the production dashboard confirmed the prior Worker version and the D1 ledger with all three indexes. The owner confirmed that three distinct valid reports reached the private inbox and matching hashed ledger entries. The owner then requested a stricter cooldown; the two-minute limit replaces the earlier three-per-minute limit without any schema or credential change. A 429 retains the draft and provides a general retry suggestion of at least two minutes; identical reports or the daily quota may require a longer wait.

Release evidence (December 17, 2026 Pacific time): PR #29 merged after Bug report tests run 50225722890 passed (Worker SQLite fixtures and Chromium feedback UI); Pages run 50225875577 succeeded. Worker version e2da8f6d was deployed to 100% of traffic with the database binding and encrypted Turnstile secret preserved. A real owner-submitted test was accepted; an immediate repeat submission showed the live two-minute rate-limit warning and preserved the draft. Read-only D1 verification confirmed one accepted test since deployment, zero accepted cooldown violations and zero missing report rows. The exact two-minute boundary, ten-minute duplicate window, daily cap, rollback, privacy and expiry were verified by automated Worker tests rather than flooding the production inbox. Live retesting of the elapsed cooldown and daily/duplicate boundaries can be done during routine maintenance.

Maintenance deployment order (migration already applied): (1) run `bug-report/abuse-migration.sql` in production D1 console (additive, rerunnable, does not touch reports); (2) deploy updated `bug-report/worker.mjs` in the existing production Worker, preserving DB and TURNSTILE_SECRET; (3) test an accepted report and immediate distinct retry (429); verify the elapsed cooldown (201), duplicate after cooldown but within ten minutes (429), and daily quota with offline fixtures; (4) publish frontend response/privacy update. If the Worker fails, roll back to the previous Worker version; the extra table is harmless. The transactional D1 batch checks quota and saves reports together, avoiding race conditions. This caps accepted submissions, not requests that fail Turnstile or overall Worker quota. Monitor free limits; keep advanced blocking deferred. Cloudflare D1 batch documentation: https://developers.cloudflare.com/d1/worker-api/d1-database/#batch
