# Performance audit — Update 11

Baseline: `d52cdeff8e1608074625b4131accf39df225f546` (through PR #34). Measurements taken on December 19, 2026 using Chromium 156.0.8078.79 on the selected Linux Cloud machine. [Machine-readable evidence](release-audit-evidence.json) includes hashes, all samples, heap checkpoints and source-access results.

## Changes driven by measurement

The returning Home page prepared two unused practice recordings and rendered the hidden study library. It now prepares audio in Practice and builds the study-library rows when that panel is opened. The library retains both banks, search, filters and playback.

Closed notebook cards constructed all attempt rows, including histories on a hidden panel, during every grade. Attempt details and controls now build when the question is opened in the notebook. Every saved attempt remains in storage, search and exported backups; a 1,000-attempt round trip exercises that contract.

## Controlled results

| Measure | Before | After |
|---|---:|---:|
| Returning Home: audio requests per run | 2 | 0 |
| Returning Home: hidden library rows | 100 | 0 |
| Stress fixture: initial DOM elements | 10,662 | 951 |
| Grade + render median | 20.7 ms | 7.4 ms |
| Grade + render p95 (200 grades) | 31.5 ms | 12.0 ms |
| Desktop DOM-ready median (3 runs) | 356.3 ms | 467.2 ms |
| CPU-4x / 390 px DOM-ready median (3 runs) | 1011.8 ms | 787.4 ms |

The stress fixture starts with 100 attempts on each of 100 civics questions, then adds 200 attempts on one question. After the change, DOM elements remain at 951 through the run. From checkpoints 50 to 200, renderer listeners remain at 185 and retained JavaScript heap grows by 0.11 MiB while new history is deliberately retained. No runaway node/listener growth was observed in this loop. It is a stress test, not a multi-hour physical-device soak or a measurement of native audio-process memory.

## Lighthouse and startup limits

Lighthouse 13.9.1 ran three isolated mobile-simulation audits per revision on the local static server. Each run uses fresh browser state; the initial page includes the first-visit welcome dialog. Scores below are medians, not field Core Web Vitals.

| Lighthouse category | Before median | After median |
|---|---:|---:|
| performance | 93 | 93 |
| accessibility | 100 | 100 |
| best-practices | 100 | 100 |
| seo | 100 | 100 |

Startup measurements vary and are mixed; this audit does not claim an across-the-board loading-speed improvement. The measured wins are reduced unused downloads, fewer hidden DOM elements and faster grading with substantial stored history. Automated accessibility scores cover the initial tested page, not full WCAG conformance.

The local server does not apply gzip or production cache headers. Its compression/cache diagnostics are not findings about GitHub Pages. Unused CSS/JS includes other study panels and both banks; keeping that data local preserves offline/static operation. No model, framework, analytics, service worker or app dependency is added. Preliminary runs against a stale server or concurrent browser load were excluded; the committed Lighthouse comparison uses isolated runs.

The measurements precede the final valid-record serialization compatibility fix; CI checks the final source against the resource/DOM budgets. Lighthouse was not repeated for that compatibility-only change.

## Reproduce and maintain

Build the static edition and serve it on an unused local port. With Playwright and Chromium available:

```sh
TEST_URL=http://127.0.0.1:3001/ python3 tests/performance_audit.py --check --output test-results/performance.json
```

Use `--html /path/to/earlier-index.html` for a baseline. Do not use `--check` on the older implementation: it intentionally violates the new resource/DOM budgets. Lighthouse is an optional audit dependency (`lighthouse@13.9.1`), installed outside the app checkout. Run it serially with other browser work stopped. GitHub CI checks bounded DOM/heap growth and unused Home audio; timing samples are diagnostic rather than a brittle universal speed promise.

Physical mobile loading, prolonged real-device audio use, OS speech engines and assistive technology remain manual acceptance work. Re-run the audit after measured regressions or substantive changes rather than expanding the feature set.
