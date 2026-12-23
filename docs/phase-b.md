# Phase B local release checks

Base: PR #58 at 76e9cac. Windows, December 23, 2026. This review covers the candidate before deployment.

- Preserve districts120.json byte for byte. Windows CRLF conversion broke the verified checksum in a fresh checkout. The ZIP transition now validates 33,585 entries. Keep the digest check and verify the seated House roster after January 3.
- The optional benchmark reports null for peak process RSS when the operating system lacks the resource module. Never treat that value as zero.
- Passed 17 Python unit tests and both Node test files. Chrome passed onboarding, both exam banks, grading (4,408 accepted and 800 exclusions), backup recovery, feedback, ZIP, review and notebook contrast. The local performance test used three runs per CPU setting. Median DOM ready was 243 ms desktop and 1,591 ms at 4x CPU throttling. Across 200 attempts grading and rendering took 7 ms median and 9.8 ms p95. These exclude production network and model startup.
- Local Windows Firefox and Edge launches exited before navigation. WebKit timed out awaiting active audio. A diagnostic replay observed advancing audio for both banks and writing, and completed the remaining flow. Retain the strict playback check. The base PR passed its GitHub ZIP checks workflow, which includes Linux Firefox and WebKit.
- Defensive checks covered launcher request boundaries, backup and malformed storage, text rendering, report validation and quotas. Live Cloudflare configuration, account permissions and private retention settings were outside these tests.
- Before release, rerun CI on the integrated changes. Check physical microphone permissions, recording, stop, retry, and typing with denied access on Opera GX and iPhone Safari. Keep speech accuracy claims limited to measured data.
