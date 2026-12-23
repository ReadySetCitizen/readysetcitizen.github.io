# Privacy and security operations

## Boundaries and controls

| Surface | Risk | Control and verification |
|---|---|---|
| Public Pages and guides | Stale advice, unexpected network disclosure | No app analytics. Disclose host IP logging, state requests and optional provider processing. Check the publication workflow and public health runs. |
| Shared devices and exports | Other users see attempts, location or transcripts | Explain reset, browser data clearing and separate backup removal. Treat imported data as untrusted text. Run reliability and launcher tests. |
| Audio | Unintended capture or provider processing | Require a user action, preserve typing and stop/retry, keep Moonshine local. Check remote browser options before enabling them. Never retain recordings for diagnostics. |
| Report dialog and Worker | Private text, spam, forged submissions | Limit input, check origin and Turnstile, use bound parameters and keyed rolling quotas. Keep D1 private. Treat every message as untrusted, including links. |
| Deployment | Dependency changes or tampered assets | Pin Actions, review Dependabot diffs, verify model checksums, keep deployment rights in Pages. Never grant secrets to untrusted PRs. |
| Directories | Stale, incomplete or misassigned answers | Require fresh snapshots, inspect errors and map expiry. A fresh timestamp cannot establish who holds office. |

## Report handling

Review reports weekly in the private D1 dashboard. Restrict access to maintainers who need it. Avoid copying submissions into issues, commits, chat or logs. Use a redacted reproduction for debugging. Remove sensitive and child information promptly. Target deletion of resolved reports within 30 days of resolution. This is a manual operating target. No automated deletion or guaranteed deadline is advertised. Verify provider backup and log retention separately.

For a privacy request, match the exact random report ID in the private inbox. Never disclose a report or reveal whether it exists to a requester. Verify the scope before authorizing removal. If the ID is absent, use minimal non-sensitive details to locate the message. Avoid guessing when several records match. Remove the request after processing. The rate ledger is separate and expires on subsequent verified activity. The form is one-way. If a two-way statutory request channel becomes necessary, provide a monitored private contact before relying on this form.

## Incident response

1. Record detection time, scope, affected systems and owner privately. Contain exposure by disabling only the affected integration or reverting to the last safe build.
2. Preserve limited evidence with restricted access. Rotate exposed credentials and review Cloudflare access, D1, Worker logs and GitHub Actions. Do not publish transcripts or report IDs.
3. Assess affected people, locations and data types promptly with qualified counsel. Check jurisdiction-specific notice duties and deadlines. Document decisions and notifications.
4. Patch and retest, verify public assets and restore affected services. Record a sanitized follow-up and corrective action.

## Monitoring and inventory

Check failed Actions and warnings in GitHub. The public health workflow runs four times daily, independent of release availability. Enable repository notifications for failed runs. Confirm the 120th roster after seating. Deployment can still succeed when optional feeds fail. Keep manual district selection and typed practice available. The inventory workflow generates a CycloneDX inventory of direct workflow actions, optional speech models, Transformers.js and pinned benchmark packages and includes separate model and benchmark manifests. This does not enumerate every bundled component. Verify code scanning settings on GitHub. If default CodeQL setup is active, reconcile it with the advanced workflow before enabling both.

## Rights and policy review

Keep Inter-LICENSE.txt and local-speech/NOTICES.txt with distributions. Verify upstream licenses for each new model revision. The MIT, Apache and font notices do not establish permission to redistribute generated voice recordings. The Edge packs are retired. Keep the [Kokoro source record](narration.md) with the replacement recordings and verify rights separately before adding any new voice. Check government materials individually for attribution, third-party exceptions and marks. Do not imply USCIS endorsement. No new repository-wide license is granted here.

Review disclosures when changing vendors, adding tracking, collecting accounts or recordings, targeting children or entering new markets. Hosting details: https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages
Turnstile: https://www.cloudflare.com/turnstile-privacy-policy/
California guidance: https://cppa.ca.gov/faq.html
FTC guidance: https://www.ftc.gov/business-guidance/resources/protecting-personal-information-guide-business
