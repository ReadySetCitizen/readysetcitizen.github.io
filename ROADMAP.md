# ReadySetCitizen roadmap

Read AGENTS.md first. Work in order where dependencies allow. Apply privacy, accessibility and accuracy checks throughout. Each row includes its remaining work.

|Update and priority|Scope and dependencies|Status and test evidence|Acceptance and remaining work|
|---|---|---|---|
|0 High|Audit, branch, docs and workflow baseline|Completed · inspected upstream b84bef1 and successful Pages run|Keep docs and storage contracts current|
|1 Critical|Search metadata and discovery after audit|Implemented and deployed · Pages run 48983948047 succeeded; owner-provided release report confirms asset/browser checks|Monitor indexing and search performance; keep canonical, structured data, public assets, crawlable copy, social previews and Google file intact|
|2 High|Private feedback after audit|Interface deployed; blocked for live delivery · draft and mocked retry passed|Accessible categories and optional email, owner-approved recipient, test delivery and failures|
|3 Critical|Simplify entry and navigation after audit|First iteration deployed · Chromium home actions and thresholds passed|Review remaining dense menus. Start, browse or take mock test easily, preserve advanced tools and both themes|
|3.1 Critical — next regression fix|Restore ZIP-first U.S. representative lookup on hosted GitHub Pages and preserve local edition support|Planned · source inspection confirms hosted UI hides ZIP and existing lookup calls local-only API|Make five-digit ZIP lookup the primary location setup, with manual state/district selection always available. Use a vetted, current, free static-compatible ZIP-to-district data source or equivalent; avoid paid services or new personal-data providers without owner approval. Show all candidate districts for ambiguous ZIPs, require explicit selection or official House.gov address confirmation, never guess. Resolve representative from existing current-official data; update location-dependent civics answers for both exam versions, preserve verified/manual overrides appropriately, save confirmed location locally, remove hardcoded prefilled location defaults for new users. Keep existing official lookup link and manual fallback for invalid ZIP, no match, vacancy, stale data or lookup failure. Test single/multiple districts, at-large states, leading zeros, changing locations, mobile, both themes, static hosting, local launcher and existing progress. Verify live before marking complete.|
|4 Critical|Speech research and baseline after audit|Researching · initial transcript benchmark recorded in docs/speech.md; real microphone and accent testing pending|Compare browser, local and hybrid approaches on consented accent/noise samples, latency, cost, privacy, memory and devices|
|5 Critical|Recognition and meaning after 4|First improvements deployed · release report: 27/27 clear cases passed, 3 ambiguous unresolved; real microphone testing pending|Calibrate confidence gate. Separate transcription, knowledge and optional English coaching. Test paraphrases, negation, multiple answers, pauses, retries and manual fallback|
|6 Critical|Interview bank after source review|Planned · untested|Date USCIS, N-400, policy and demo sources. Label illustrative variants. Cover greetings, oath, identity, residence, work, travel, family, eligibility, comprehension, tests and closing with fictional profiles|
|7 Critical|Guided interview after 5–6|Planned · untested|Both exams, spoken prompts, hints, repeat, clarification and separated feedback with no eligibility prediction|
|8 Critical|Conversation after 7|Planned · untested|Evaluate structured vs local hybrid. Test context, follow-ups, realistic, challenging, N-400 and English modes without storing transcripts|
|9 High|Useful search pages after 1 and reviewed content|Planned · untested|Unique linked civics, exam, English, mock, guide, FAQ, about and privacy resources only where useful. Test routes and sitemap|
|10 High|Accessibility after each UI change|In progress · Chromium 320–1200 px, theme and dialog smoke passed|Check WCAG 2.2 AA, touch, screen readers, reduced motion, mic, playback, focus and menus on Chrome, Edge, Firefox and Safari|
|11 High|Performance after baseline|Planned · untested|Measure Lighthouse, startup, JS, memory, caching and mobile audio. Lazy-load optional models before release|
|12 High|Trust after content and data audit|Planned · untested|Verify official links, dates, grading caveats, errors, correction flow and third-party disclosures|
|Ongoing High|Maintenance after release|In progress · owner reports Search Console verification and initial indexing request|Review scheduled feeds, feedback, regressions and search coverage. Recheck verification on every deployment|

Playback follow-up (10) · Chromium decoded and played samples from both bundled sets. Browser voice selection tested with simulated voices sharing a URI. Real device voices, Safari, Edge and Windows neural service remain to be checked.

Playback comparison · Four Kokoro samples at /voices/ for selection. Keep active narrators unchanged pending listening feedback. Check full-bank pronunciation, encoding size and license requirements before expanding.

Narration (10) · Original 9.3 selected as the web default after comparison. All 509 MP3s matched the uploaded archive. Chromium verified automatic selection, speed retention, mock and regular practice, playlist audio and matching current-answer guards. Unmatched dynamic answers depend on device speech.

Natural narration · Jenny is preferred over the original standard recordings. Static packs use the 9.3 launcher's Microsoft voice IDs with 509 clips per pack. Check availability of Davis before offering any future recording pack. Device-only Davis and dynamic speech still need real-device testing.
