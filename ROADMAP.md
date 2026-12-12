# ReadySetCitizen roadmap

Read AGENTS.md first. Work in order where dependencies allow. Apply privacy, accessibility and accuracy checks throughout. Each row includes its remaining work.

|Update and priority|Scope and dependencies|Status and test evidence|Acceptance and remaining work|
|---|---|---|---|
|0 High|Audit, branch, docs and workflow baseline|Completed · inspected upstream b84bef1 and successful Pages run|Keep docs and storage contracts current|
|1 Critical|Search metadata and discovery after audit|Testing · local assets and navigation passed|Verify canonical, structured data, public assets, crawlable copy, social previews and Google file|
|2 High|Private feedback after audit|Blocked for live delivery · draft and mocked retry passed|Accessible categories and optional email, owner-approved recipient, test delivery and failures|
|3 Critical|Simplify entry and navigation after audit|In progress · Chromium home actions and thresholds passed|Review remaining dense menus. Start, browse or take mock test easily, preserve advanced tools and both themes|
|4 Critical|Speech research and baseline after audit|Researching · transcript baseline recorded in docs/speech.md|Compare browser, local and hybrid approaches on consented accent/noise samples, latency, cost, privacy, memory and devices|
|5 Critical|Recognition and meaning after 4|In progress · 27 clear cases passed, 3 ambiguous unresolved|Calibrate confidence gate. Separate transcription, knowledge and optional English coaching. Test paraphrases, negation, multiple answers, pauses, retries and manual fallback|
|6 Critical|Interview bank after source review|Planned · untested|Date USCIS, N-400, policy and demo sources. Label illustrative variants. Cover greetings, oath, identity, residence, work, travel, family, eligibility, comprehension, tests and closing with fictional profiles|
|7 Critical|Guided interview after 5–6|Planned · untested|Both exams, spoken prompts, hints, repeat, clarification and separated feedback with no eligibility prediction|
|8 Critical|Conversation after 7|Planned · untested|Evaluate structured vs local hybrid. Test context, follow-ups, realistic, challenging, N-400 and English modes without storing transcripts|
|9 High|Useful search pages after 1 and reviewed content|Planned · untested|Unique linked civics, exam, English, mock, guide, FAQ, about and privacy resources only where useful. Test routes and sitemap|
|10 High|Accessibility after each UI change|In progress · Chromium 320–1200 px, theme and dialog smoke passed|Check WCAG 2.2 AA, touch, screen readers, reduced motion, mic, playback, focus and menus on Chrome, Edge, Firefox and Safari|
|11 High|Performance after baseline|Planned · untested|Measure Lighthouse, startup, JS, memory, caching and mobile audio. Lazy-load optional models before release|
|12 High|Trust after content and data audit|Planned · untested|Verify official links, dates, grading caveats, errors, correction flow and third-party disclosures|
|Ongoing High|Maintenance after release|In progress · owner reports Search Console verification and initial indexing request|Review scheduled feeds, feedback, regressions and search coverage. Recheck verification on every deployment|
