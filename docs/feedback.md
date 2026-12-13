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
