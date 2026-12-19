# Practice and setup follow-ups — owner feedback, 2026-12-14

This is an active implementation backlog, not a report of completed fixes. The Interview simulator remains retired. Read AGENTS.md and ROADMAP.md. Keep the site free, preserve both exam banks, all current local progress and backups, hosted/static and Windows editions, manual corrections, audio controls and privacy. Use separate branches and regression tests; the owner has standing authorization for merging tested changes (see AGENTS.md). Reserve the difficult acoustic, grading and playback work for Codex.

## 4.1 / 5.1 — Accent-inclusive speech recognition and grading

The owner reports speaking the intended answers correctly and seeing the following results. These are user-reported displayed text examples, not verified raw audio, measured WER or a representative sample. Exact question IDs, exam version, confidence, raw recognition events, browser/device and actual acoustic data are missing. The 22 observations include one repeated report. Preserve them as regression investigation cases, not a list of accepted aliases.

| Displayed transcript | Accepted answer(s) shown | Displayed result | Investigation |
|---|---|---|---|
| Broadway to | World War II | Correct | Investigate possible false accept; confirm question/version and actual audio |
| Mexicano | Mark Takano | Saved for review | Name recognition |
| two two | two (2) | Saved for review | Repeated number |
| chicken balances | checks and balances / separation of powers | Saved for review | Phrase recognition |
| 9 9 | 9 | Saved for review | Repeated number |
| just diploma | U.S. diplomat | Saved for review | Phrase recognition |
| definition | Gavin Newsom | Not supplied | Name recognition |
| Gavin Nissan | Gavin Newsom | Saved for review | Name recognition |
| 6 6 | six (6) | Saved for review | Repeated number |
| to send it in the house | the Senate and House (of Representatives) | Saved for review | Phrase recognition |
| Freda slaves | freed the slaves (Emancipation Proclamation) / saved (or preserved) the Union / led the United States during the Civil War | Saved for review | Phrase recognition |
| Katie Vance | JD Vance | Saved for review | Name recognition |
| to to | two (2) | Saved for review | Homophone/repetition |
| 445 | four hundred thirty-five (435) | Saved for review | Wrong quantity in transcript; never accept literal 445 as 435 |
| I changed to the Constitution | a change (to the Constitution) / an addition (to the Constitution) | Saved for review | Possible recognition/paraphrase issue |
| 99 | 9 | Saved for review | Possible duplication; genuine 99 must remain incorrect |
| 40 Freddy original colonies | because there were 13 original colonies / because the stripes represent the original colonies | Correct | Investigate possible false accept; check numeric contradictions |
| chicken balances | checks and balances / separation of powers | Saved for review | Repeated report, retained |
| four four | four (4) | Saved for review | Repeated number |
| Americano | Mark Takano | Saved for review | Name recognition |
| review loss | reviews laws | Saved for review | Phrase recognition |
| 547 rights | fought for civil rights | Saved for review | Phrase/numeric recognition |

### Implementation and tests (Codex)
- Inspect actual recognition callbacks, committed/final/interim segments, restarts, continuation, auto-check and grader. Current settleVoice() auto-checks the browser's primary transcript when fresh speech is present and auto-check is enabled; this can incorrectly save misrecognitions as knowledge mistakes. Distinguish genuine speech-recognition errors, duplicate assembly, semantic grader false rejects and false accepts. The two displayed Correct cases warrant a separate grading audit, not automatic promotion of misheard answers.
- Reproduce with synthetic callback fixtures and manually verified test recordings from consenting speakers with diverse accents, speech speeds, devices and noise. Do not infer pronunciation quality or accent performance from this transcript-only report. Compare browser engine with optional local/hybrid candidates, including cold/warm latency, memory, download and compatibility; no paid API, no unapproved new provider, no mandatory large model or recording retention. Report held-out speaker results, name/number accuracy, WER, false accept/reject and clarification rates; don't tune to one person's voice alone.
- Investigate repetitions ("two two", "9 9", "6 6", "four four", "to to") at event/segment level. Avoid indiscriminately collapsing arbitrary numbers or separate required answers. Genuine typed/spoken 99, 445, wrong names, wrong wars, wrong quantities, negations and duplicate multi-answer concepts must not be silently accepted. Never replace "Mexicano" or "Americano" with an expected name or bias recognition toward the correct answer. Keep the actual primary transcript visible; if uncertain offer quick correction/retry or confirmation before recording a knowledge mistake. Keep hands-free behavior for sufficiently reliable cases with explicit user preference, and preserve manual grade override.
- Validate both banks and current-answer/manual-profile paths using exact canonical answers, equivalent typed wording, reported transcripts and deliberately incorrect near matches. Resolve question IDs against the actual bank before defining verdicts; multiple distinct answers must still satisfy required counts. Cases labelled Correct in the report are possible false accepts of text, not proof of incorrect spoken answers. No 100% real-world claim. Run tests/speech_baseline.py, tests/speech_review.py, tests/grading_coverage.py and relevant Practice/notebook regression; independently review real audio only with permission and keep recordings outside Git.

## 11.2 — Auto-play next question (with 11.1 playback latency)

- Default enabled for civics and writing: when Next actually advances to a new gradable question, read the civics prompt or play the writing dictation exactly once. Keep the existing Listen and Slow replay buttons. Add an easy-to-find persistent local preference to turn this off; respect the user's choice after reload. Initial session playback, reading exercises and other navigation stay unchanged unless separately approved.
- Reuse existing speak(), warmAudio(), preloadCurrent() and playback cancellation/token lifecycle. Coordinate preloading with 11.1; do not add a second uncontrolled player. Trigger from the explicit transition, not generic render(), grading changes or unrelated settings refresh. On final question, unavailable data, exit, rapid Next or starting microphone, cancel stale/pending playback. No automatic microphone start or reading a correct answer before the learner attempts a response. Respect speed, voice, keyboard navigation, supported browsers, autoplay denial and typed fallback.
- Verify Next button and keyboard equivalent, both exams, regular/missed/custom/mock modes, writing dictation, opt-out and reload, replay after autoplay, rapid advancement, stopped recording, unavailable audio/current answer, route exit, completion and both themes. Test real audible startup with 11.1. Prefer separate reviewable commits; Codex handles substantial shared playback changes.

## 10.1 — Mistake notebook

Keep the existing All / Civics / Writing / Reading category tabs and search bar. Remove the top summary/status strip (Need review, Corrected, Total mistakes, Repeated mistakes), redundant Status selector and redundant Sort by selector. Replace with two independently collapsible sections, like Word outline headings:

- Needs review (open initially): existing pending mistakes; show count in heading.
- Corrected (below, proposed collapsed initially): mistakes already corrected, with retained history and count.

Sort BOTH groups by lowest unrounded historical accuracy first; tie-break by most mistakes, then stable question number/ID. Accuracy is correct graded attempts divided by total graded attempts, using existing stored counters; do not rewrite records or reset historical misses. Show percentage with an accessible text label and graded-attempt count. Bands: red below 50%, amber 50–79%, green 80% and above; use theme-compatible contrast and text, not color alone. Handle missing/zero denominator without claiming 0% for unknown data. Show a clear empty state per group. Search and category filter apply to both groups; results must not disappear just because one group is collapsed. Preserve group expansion during ordinary rerenders. Retain practice selected/matching questions, removal/exclusion/restore, individual answer histories, corrected/pending transitions and pagination or equivalent bounded rendering. Corrected must move back to Needs review after a new confirmed wrong attempt; a correct retry moves it down without erasing history. Ensure filter changes, selection and batch practice are predictable; keep existing storage and import/export compatibility. Test both themes, narrow screens, keyboard, sorting ties, category/search, multiple misses, transitions, selection/exclusion and backup roundtrip. The implementation keeps 10 rows per page in each group and expands the individual question to reveal its history, practice, selection and removal actions. Display percentage to at most one decimal (truncate so the displayed value cannot cross its band); unknown denominators sort last. Practice matching questions includes both groups, even when collapsed. ChatGPT handles a bounded UI change; Codex for substantial state refactor.

## 3.4 — ZIP lookup with Enter

Owner reports having to click Find district manually after entering ZIP and pressing Enter. Inspection of main shows `$('profileZip').onkeydown=e=>{if(e.key==='Enter')lookupZip()}`; an Enter handler already exists. Reproduce the reported behavior before claiming root cause. Ensure focused ZIP field Enter invokes the same validated lookup as clicking Find district, exactly once, preventing unintended form submission/navigation and ignoring key repeat or IME composition where appropriate. Keyboard action must give visible feedback and candidate choices, handle invalid input, network failure/timeout, stale responses, leading zeros, manual fallback and mobile keyboard; no automatic district selection or setup confirmation. Test both keyboard and button paths in onboarding and ZIP fixtures. Coordinate with the 3.3 visual tutorial. A small ChatGPT fix is preferred.

## Proposed implementation order

1. ChatGPT: 3.3 + 3.4 setup guidance and keyboard fix; 10.1 notebook presentation in a separate change.
2. Codex: 4.1 + 5.1 speech recognition and grading investigation as highest reliability priority, and 11.1 + 11.2 playback latency and automatic narration on separate branch(es). Can run independently from setup/notebook work, but avoid concurrent conflicting edits in index.html; rebase/reconcile and run full regression before release.
3. Complete 10/11/12 accessibility, performance and final audit. Maintain 2.1 and 9.1 verification work. Do not resurrect Interview.

Implementation follow-up: Updates 3.3 and 3.4 merged in PR #23 after Actions 50194891934 passed. After PR #24's spotlight passed and was deployed, the owner requested removing the shade and simplifying the ordered setup; see docs/onboarding.md for current status. PRs #25–27 finalized ordered setup, ZIP-first fallback, About and separated exam-card pulses. Notebook and microphone preference refinements merged in PR #28; deeper recognition, grading and playback items remain backlog. No microphone recordings collected.

Updates 11.1/11.2 implementation: [Practice audio](practice-audio.md) documents the bounded next-clip cache, immediate bundled normal-practice fallback, saved default-on Next narration, lifecycle regression and measured preparation timings. Original-device audible startup and browser/device acceptance remain open.
