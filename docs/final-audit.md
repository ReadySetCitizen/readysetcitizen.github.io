# Final engineering and release audit — Update 12

Audit date: December 19, 2026. Core feature development is frozen. The work here fixes measured performance and malformed-data failures and records the remaining sign-off gates. This is a Codex engineering review; it is not an independent content certification or a guarantee of official grading.

## Engineering findings and fixes

- Malformed entries inside otherwise valid saved progress could stop startup. Stored progress and imports now share validation of known question IDs, counters and attempt records. Invalid entries are skipped in memory with a warning; loading preserves the original stored value. Both banks, legacy totals, exclusions, manual corrections and valid attempt histories retain their storage/backup contract.
- A failed storage write probe previously discarded history that was still readable. Loading now separates reading from writing, retains readable history when writes fail and keeps the existing export/storage warning path. New attempts remain usable in memory when persistence fails.
- Profile imports now reject inherited state names and malformed field types before using them as location/date values. Prototype-named question IDs cannot become saved records. User answers and transcripts render as text, including a markup-shaped test string.
- Hidden library rows, unused Home audio and eager notebook history caused avoidable work. See the [performance audit](performance-audit.md) for measured before/after evidence and limits.

The regression coverage includes a 1,000-attempt history, a real download/import round trip, both banks, malformed storage, write failure and safe text rendering. No learner data or microphone audio is used in the tests.

## Content and government information

The code retains 100 questions for the 2008 bank and 128 for the 2025 bank, plus the existing reading/writing practice examples. The all-bank grader suite exercises canonical answers and negative controls, including numbers, negation, distinct-answer counts, current-profile names and manual overrides. These are internal consistency/regression checks; a grader accepting its own answer bank is not proof that the bank matches USCIS.

A fresh source-by-source comparison remains **blocked**. This environment received HTTP 403 from the known [2008 question PDF](https://www.uscis.gov/sites/default/files/document/questions-and-answers/100q.pdf), the [2025 materials page](https://www.uscis.gov/citizenship-resource-center/naturalization-test-and-study-resources/2025-civics-test), [current-answer updates](https://www.uscis.gov/citizenship/testupdates), and the [policy chapter](https://www.uscis.gov/policy-manual/volume-12-part-e-chapter-2). A normal browser attempt also received Access Denied. The exact current 2025 PDF could not be resolved through that blocked page. Official PDFs supplied by the owner, or a successful authorized official-source retrieval, are needed before marking this comparison complete. No bank answers or eligibility rules are changed using unavailable source material.

All 50 deployed state snapshots matched freshly parsed House, Senate and NGA directory values, and none reported snapshot errors at the audit time. This checks consistency with the existing providers; NGA is an association directory, and the shared parsers are not an independent manual review of every officeholder. The national USCIS-sourced answers could not be independently reconfirmed here. Snapshot timestamps do not by themselves prove that every field is current. Existing stale/partial/vacancy/manual-profile tests remain release gates.

The published local-link check passes 153 links/resources/fragments across 10 HTML files. Of 12 distinct external links, five responded successfully and seven USCIS links returned 403. Blocked links are classified as unverified, not asserted broken or valid. [Access results](release-audit-evidence.json) preserve the tested URLs and statuses.

## Privacy and application boundaries

The privacy guide now explicitly explains that saved attempts may contain typed answers and speech transcripts, that exports include them, that history reset differs from clearing all browser site data, and that GitHub Pages processes normal hosting requests. Hosted ZIP lookup uses a public candidate index; the local edition may send a ZIP to its lookup provider. Recognition may use the browser provider; optional synthesis may send study text. The app does not retain microphone recordings or automatically upload saved study progress.

Source review and offline tests cover the bug-report payload, input limits, Turnstile verification, parameterized storage, rate-limit transactions and private read boundary. The frontend carries the public widget key and endpoint; the secret remains a Worker binding. No production report was submitted, private inbox queried, credential retrieved, or Worker configuration changed in this audit. Cloudflare can process network metadata; the pseudonymous abuse ledger and its pruning behavior remain disclosed. Free-plan capacity/monitoring remains an owner maintenance responsibility.

The launcher boundary suite checks the static-file allowlist, unexpected Host headers, cross-site API requests, unsupported routes and invalid synthesis arguments without running synthesis or installing a voice package. The server binds locally. This review and its tests do not certify every possible security issue or platform-specific Windows behavior.

## Browser and workflow acceptance

The Chromium checks cover setup and ZIP error paths, both banks and mock thresholds, reading/writing, mistake-note grouping/history, exclusion/restore, backup restoration, narration, playback fallbacks, cancellation, microphone simulations, keyboard navigation and responsive themes. Firefox and WebKit core-workflow smoke tests are required CI gates for this change. Linux WebKit is not an iPhone/Safari hardware test; Chromium is not a test of Windows Edge voices. Local Cloud Firefox/WebKit launches were limited by sandbox/cache/dependency availability, so CI uses its standard supported Ubuntu browser dependencies.

Automated accessibility results and keyboard/theme/viewport tests supplement, rather than replace, screen-reader, touch and real-device checks. Recognition accent accuracy, microphone behavior and physical audible startup remain unverified without real devices and consented recordings. Manual grading corrections and editable transcripts remain the fallback.

## Maintenance and completion gates

| Gate | Status / next action |
|---|---|
| Feature scope | Frozen; fix demonstrated defects and maintain existing behavior |
| Performance engineering | Measured and optimized; CI guards the identified resource/DOM issues |
| Internal reliability/privacy review | Covered by the new and existing regression suites; exact CI/release evidence belongs in the PR |
| Official bank/policy/national-answer comparison | Open: USCIS 403; obtain the official documents and complete the independent comparison |
| Real speech/device/accessibility acceptance | Open: owner study sessions, iPhone/computer, assistive technology and physical audio timing |
| Google visibility | Keep the planned January 1, 2027 Search Console/branding/indexing verification; HTTP/SEO checks do not prove rankings or indexing |
| Congressional map rollover | The 119th ZIP candidate map expires January 3, 2027 at noon Eastern. Review the 120th map/member sources and existing location confirmations; expiry must retain manual selection. See the ZIP documentation/tests |
| Ongoing maintenance | Six-hour public-directory publication, failed-feed/quota monitoring, private user reports and focused regression fixes |

The existing location scope is 50 states; DC and territories remain outside that documented scope. This audit does not expand it. Maintenance mode should not be presented as full source/device sign-off while the open gates above remain.
