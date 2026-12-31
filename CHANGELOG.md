# Changes

## Project overview

Added a setup-free sample question link, documented the grading replay and clarified ZIP lookup, feedback delivery and browser test prerequisites. No runtime changes.

## Narration replacement

Replace three Edge-generated narration packs with local Kokoro recordings. Retire online launcher synthesis and preserve saved voice choices.

## Integrated candidate — review only

- Combined the Phase A release fixes and Phase B portability changes. See the [release review](docs/release-candidate.md).

## Phase B portability

- Preserve the verified district file on Windows and allow benchmark tests without Unix memory reporting.

## Phase A — review pending

- Prepared the Census district transition, corrected Lincoln grading and narration in all three voices, expanded civics answer tests and fixed notebook contrast.

## Civics answer review

- Both exams recognize more spoken dates, harmless fillers and equivalent civics answers. Conflicting names, numbers and denials have additional checks.
- Review a transcript, edit it or try again before saving a grade. Name similarity alone never earns credit.

## Moonshine retry

- Practice retries empty or discarded Moonshine results once. Longer clips use the original filtered speech without extra gain or padding. Recovered text requires review.

## Independent speech evaluation

- Added a Moonshine worker option and a separate Common Voice sample to the offline evaluation tool. The study site and grading logic are unchanged.

## Simpler voice setup

- First Speak sets up local recognition automatically on supported devices. Remember explicit browser speech choices.

## Faster on-device answers

- Fixed Practice starting Whisper when Moonshine was selected. Start Moonshine transcription during the quiet pause and restore the saved model without silently downloading missing files. Added optional browser drafts on supported desktops. Conflicting final transcripts stay editable.

## Number transcription

- Request a single utterance for automatic single-digit answers. Preserve withdrawn drafts for review and offer local recognition if browser speech returns no words. Retry short empty Moonshine results locally for review.

## Short spoken answers

- Start the quiet countdown for brief speech even when browser transcription is waiting for Finish. Preserve the selected pause and existing grading rules.

## On-device speech in Practice

- Added optional Moonshine Base for both civics versions under Microphone settings. Kept browser recognition and typed answers. Local failures leave the transcript for review without online retry.

## Optional Moonshine microphone check

- Added Moonshine Base alongside Whisper on the separate speech check. Both run locally after an explicit download. Practice and grading are unchanged.
- Added a matched browser comparison for Moonshine V2 Small with complete 5 ms input frames.

## Speech model comparison

- Added a repeatable comparison of five local speech models and three ways to combine transcripts. The check runs outside Practice and uses public and bundled audio only.

## Speech evaluation across speakers

- Added a reproducible browser check on independent Common Voice English recordings with aggregate metrics. Added conservative spelling hints for joined initials on the comparison page. Grading and raw matches stay unchanged.

## Separate speech comparison

- Moved the optional tests off the home page. Reduce low-frequency rumble and long quiet margins. Show possible name spellings separately without changing the transcript or score.

## Whisper microphone capture

- Use the preferred input with a live meter, device selector and optional browser filters. Wait for actual frames, resample after capture, and keep capture failures out of phrase scores.

## Speech check reliability

- Check WebGPU with a known clip before listening, recover on CPU and filter runaway output. Improve short, quiet utterances and distinguish browser drafts from final transcripts.

## Local speech experiment

- Added an optional 12-phrase Whisper Base English experiment at `?whisper-test=1`. Downloads require a click. CPU is the default for the experiment. Practice still uses browser recognition.

## Optional speech check

- Added a 12-phrase browser check at `?accent-test=1`. Compare primary transcripts with expected phrases and grading outcomes without saving practice attempts.

## Microphone checks

- Give guidance for quiet, persistently loud or distorted input. Ignore isolated peaks in the microphone test and adapt pause detection to quieter rooms and steady noise.

## Browser speech compatibility

- Show a direct typing and device dictation option when speech recognition is missing or fails. Keep microphone testing separate from transcription and preserve editable responses without automatic grading on errors.

## Civics answer corrections

- Accept Juneteenth for 2008 Q100, the self-government and act names for 2025 Q77, the character quotation for Q113 and the three detailed Q115 accounts. Include corresponding spoken answers and check current national name variants in both banks.

## Simplify the page footer

- Remove the extra bottom attribution line and move the citizenship FAQ link into About → More information. Keep the existing independence disclosure in About.

## Performance and final engineering audit — Updates 11 / 12

- Prepare practice audio only in Practice, render the library when opened, and defer notebook attempt details until expanded. Preserve complete saved histories, search, backups and study behavior. Publish controlled loading, DOM, heap and Lighthouse measurements.
- Validate stored progress and backups consistently; retain readable history when storage writes fail, preserve original values during load, and reject malformed/inherited profile fields safely. Clarify transcript/export and hosting privacy disclosures.
- Add data-recovery, local-link, launcher-boundary, stress and cross-engine workflow checks. Feature development is frozen. Fresh official USCIS content verification remains blocked by HTTP 403; physical-device speech/audio/accessibility acceptance and the January 2027 Google/map maintenance gates remain open.

## Keyboard navigation

- Skip repeated navigation to the active study section. Name the navigation and panels for screen readers, hide decorative symbols and highlight keyboard focus on the sample answer.

## Search appearance and study guides

- Use the navy Capitol and red star at both existing icon URLs. Keep the link preview and website name. Add an interactive sample, clearer practice topics and a homepage FAQ link.

## Practice audio — Updates 11.1 and 11.2

- Read the next civics question or dictate the next writing sentence once after Next. Default enabled, with a visible saved opt-out; retain initial-session behavior, manual Listen/Slow, voice/speed, reading exercises and completion guards.
- Prepare one bundled clip ahead, retaining at most current/next prepared clips. Normal launcher practice uses bundled audio immediately when neural audio is not prepared, while Test voice retains the explicit online test. Cancel stale preparation and prevent playback during recording or a microphone test.
- Add both-bank/mode lifecycle tests and controlled Next-to-playing measurements with a preparation budget check. Physical audible startup, original hardware, Windows neural service and other browsers/devices still need verification; see docs/practice-audio.md.

## Local speech engine research — Updates 4/4.1

- Add an opt-in local benchmark of Whisper tiny.en/base.en and Vosk small English using 42 bundled synthetic clips in clean and deterministic-noise conditions. Record script-relative word error rates, inference timing, memory and model sizes/hashes; publish measured results and limits. No default engine change, model download, new provider or website/launcher dependency.
- Add standard-library checks for scoring, number/name safety, deterministic noise and aggregation, with a small separate CI job that never downloads models. Real speakers, accents, browser/device comparison and grading impact remain open.

## Merged in PR #30 — speech grading safety

- Keep mismatched, provisional, low-confidence and continued speech editable without saving a knowledge mistake. Clear finalized primary matches still auto-check; explicit Check and manual overrides remain available. Retain uncertainty across recognizer restarts and preserve transcripts without answer-based substitutions.
- Reject contradictory colony counts in both exams. Add candidate-question fixtures for all 22 owner reports and regression checks for cumulative events, repeated numbers, confidence, restarts and progress. Real acoustic/engine benchmarks remain open.


## Unreleased — stricter bug-report spam protection

- Limit accepted reports to one per rolling two minutes per Cloudflare-observed IP, retaining the 20-per-day cap and ten-minute normalized duplicate protection. Preserve the transactional hashed ledger and existing private inbox; no new migration or secret needed.
- Clarify the retry message while preserving unsent drafts. Cover the cooldown boundary, different messages, duplicate expiry, independent IPs, rollback, daily cap and admin deletion. PR #29 passed Worker and Chromium checks (run 50225722890), Pages deployed (50225875577), and Worker e2da8f6d handled 100% of traffic. Live accepted report, immediate rejection and matching D1 ledger were confirmed; elapsed cooldown, duplicate and daily boundaries were verified offline.

## Merged in PR #28 — grouped mistake notebook and quiet pause

- Default microphone Auto-check Quiet pause to 2 seconds; retain 1, 4, 5 and 8 seconds, remove 12 seconds, and map legacy saved 12-second settings to 8 seconds while retaining supported explicit preferences.
- Replace the mistake notebook summary, status and sort controls with independently expandable Needs review and Corrected groups. Keep category/search, sort each group by historical accuracy then mistakes and stable ID, color accuracy red/amber/green, and show compact expandable question rows with attempt history, practice, selection and removal.
- Keep pagination independent per group and preserve all scoring records, local storage, backup format and exclusions. Add both-exam browser fixtures for grouping, ordering, correction/relapse, filtering, selected practice, exclusion, responsive themes and backup roundtrip.

## Unreleased — separate setup exam outlines

- Increase the gap between the 2008 and 2025 test cards to 26px on Home and Settings, keeping both expanding outlines separate at their maximum extent without reducing the pulse or changing card content.
- Test peak animated outline clearance at 320, 390, 768 and 1200px, in both themes and with keyboard focus, including stacked cards.

## Unreleased — ZIP-first lookup and About exam information

- Keep manual State and Congressional district selectors hidden until a submitted ZIP lookup finds no match, fails, or the learner indicates their district is missing. Require a confirmed district for the current ZIP before revealing Save; show the selected location without exposing unnecessary selectors.
- Restore the 2008 and 2025 civics test information, purpose, independent-site notice and official sources in About. Keep technical privacy disclosures on the linked privacy page.
- Expand onboarding/ZIP fixtures for hidden fields, missing candidate fallback, unchanged prior profile, obsolete location rejection, and About content/responsiveness.

## Unreleased — ordered setup and simpler About

- Remove full-screen shading after owner comparison, retaining the local outline and short reduced-motion-safe pulse on each new or blocked step.
- Show the two exam choices directly in Settings until an exam is selected. Show the selected test and an in-place change/cancel action. Reveal ZIP, state, district and Save in order while preserving manual location selection, existing profiles and keyboard entry.
- Simplify About, retaining concise independent-site and speech/privacy disclosures; place detailed privacy text in an expandable section. Move the study-guides link from the footer to About without retiring the crawlable guides or sitemap.
- Add regression fixtures for ordered setup, both entry points, manual fallback, returning test changes, no overlay, both themes, reduced motion and responsive widths.

## Unreleased — simpler setup spotlight

- Remove the setup tip bar, coaching text and hide/show toggle; keep the filing date as ordinary page copy.
- Gently dim the surrounding screen outside the active setup control or choices; the spotlight does not intercept clicks or keyboard input, updates on scrolling and resize, respects the existing reduced-motion pulse, and disappears once setup completes.
- Add Chromium checks for spotlight geometry, pointer transparency, both themes, mobile widths, and manual dropdown selection. Live-device verification remains pending.

- Record the owner's standing approval to merge tested ReadySetCitizen changes into main without separate confirmation, with the existing cost, privacy and destructive-change safeguards. Documentation only.

## Merged — setup guidance and ZIP Enter

- Add accessible, dismissible setup tips and next-control highlighting with a brief reduced-motion-safe attention cue on blocked study navigation. Preserve both exams, explicit location confirmation, manual setup and saved progress.
- Use one native ZIP form submission for Find district and Enter; guard repeated/composing keys and in-flight requests. Abort stale lookups on edit and provide a 12-second timeout with manual fallback.
- Add hosted/local onboarding and ZIP keyboard, cancellation, timeout, mobile-width, theme, and reduced-motion browser fixtures. PR #23 merged after Actions 50194891934 passed; live acceptance pending.

- Record owner-requested 3.4 ZIP Enter lookup, 4.1 accent-inclusive recognition, 5.1 speech-aware grading, 10.1 collapsible accuracy-sorted notebook, and 11.2 automatic next-question narration with opt-out. Preserve 22 reported transcript cases and acceptance/test criteria in docs/practice-followups.md. Documentation only; no behavior changes.

- Add planned Update 3.3: accessible game-style setup guidance, next-control highlighting and brief attention pulse on off-path clicks, preserving required onboarding and manual fallback. Documentation only. Record the retired Interview scope and successful Pages recovery in the roadmap.

## Unreleased — Pages artifact retries

- Give each Pages run attempt its own artifact name and use that exact name for deployment, so reruns cannot collide with earlier uploads.
- Wait up to ten checks for the uploaded artifact to become visible through the Actions API. Keep the six-hour schedule and existing site build unchanged.

## Unreleased — Retire Interview simulation

- Remove Interview navigation, UI, runtime modules, fictional profiles, recordings, public guide and feature-specific tests at the owner’s request.
- Remove build and launcher integration, stale guide links and sitemap entry. Rebuilds clear retired output assets. Keep civics, reading, writing, voice Practice, progress and both exam versions.
- Updates 6–8.1 are retired; prior implementation docs are historical only.


## Unreleased — Update 8.1 interview redesign

- Replace five setup modes with one interview, fictional applicant and Short/Full lengths. Reuse Practice speech controls, themes and answer navigation.
- Integrate offline coaching, strict fictional promise and flexible name/greeting responses. Reveal and narrate model answers only after confirmation. Keep both exam graders, conditional follow-ups and reading self-review.
- Narrate questions automatically; retain repeat, slow, stop and text fallback. Add separate Finish/Cancel controls, restore canceled text and guard late speech events. No new providers, charges or retained transcripts.
- Add browser coverage for coaching, narration, privacy and audio failures, launcher asset coverage and reproducible visual comparisons. Device microphone and cross-browser acceptance remain pending; no deployment.

- Prepare Update 8.1 interview polish: curated language coaching examples and bounded matching for all non-profile prompts, exact simulated oath phrase, flexible fictional name feedback, and Codex visual/voice integration handoff. No visible interview UI or narration changes yet. Correct 9/9.1 merged status.

## Unreleased — Simpler spoken answers

- Practice requests one transcript. Removed alternative answer suggestions and the extra correction prompt. Kept automatic grading and the existing grade override.
- Fixed the 2025 Bill of Rights question accepting its own title as an answer. All 228 question echoes are now tested.

## Released — Hands-free Practice checking

- Auto-check grades spoken answers after the quiet pause, including incorrect and low-confidence transcriptions. Alternative corrections update the same attempt. Manual mode remains available.

## Released — Microphone capture and corrections

- Practice shares one processed microphone input on supported desktop Chromium, respects quiet speech updates and offers editable recognition alternatives and a replacement retry.
- Interview uses the selected microphone and gathers multi-part responses before confirmation. No grading or narration changes.

## Unreleased — search guides and branding (9 / 9.1)

- Add eight standalone study/FAQ/privacy pages with crawlable navigation, unique metadata, shared responsive styling, and app links without changing onboarding. Publish nine canonical sitemap URLs. Add a 96px PNG from the existing favicon SVG, preferred site-name alternate and factual homepage description. Preserve free hosting and Google verification. Add built-site, local-launcher and responsive guide tests. Google recrawl and search appearance verification remain pending.

## Unreleased — Update 8 conversational practice

- Added four modes, confirmed-answer follow-ups, optional automatic narration, pacing and clarification requests. Guided remains the default.
- Added local intent comparison, branch tests and browser coverage. No new provider or model download.

## Released — Update 7 guided interview

- Corrected two reversed rephrasings and removed an assumption about travel from Update 6.
- Added short and full fictional interviews, in-memory practice feedback, editable speech input and 396 Jenny, Guy and Aria clips. Preserved existing progress and study banks.
- Added static and launcher support, conditional planning tests and browser regression coverage. Full source checks and real-device validation remain open.

- Expand the Codex Update 7 handoff with the complete update-by-update history, evidence, existing contracts, detailed simulator acceptance criteria and future roadmap including 9.1 and 11.1. Documentation only; no application behavior changed.

- Record owner-reported 1–5 second writing Listen delay after rapid Next as Update 11.1, with measurement and playback regression criteria. Mark interview bank merged and update Codex handoff. Documentation only; playback behavior unchanged.

- Pin browser fixture and regression jobs to Ubuntu 24.04 after Ubuntu 26.04 Microsoft APT repository returned HTTP 403 in run 49174045809. Preserve Playwright dependency installation and all test assertions; no signature-check bypass. Census job remains unchanged.

- Track Google Search appearance as Update 9.1; document Codex-first complex engineering workflow and guided simulator handoff. Confirm listed N-400 edition via indexed official form page. No search markup or simulator UI change in this batch.

## Unreleased — interview bank source review

- Extend the illustrative interview bank to 66 prompts and three fictional profiles. Review indexed N-400 form/instructions (01/20/25) and selected page images; add thematic source notes and conditional follow-ups. Full policy and video review and production integration remain pending.

## Unreleased — grading coverage

- Audit all 228 questions; fix seven rejected listed-answer examples, selected semantic paraphrases, number equivalence, original-state confusion and current-person name contradictions. Add all-bank and challenge regression tests. No external grading service.

## Unreleased — speech review

- Keep the primary transcript, request alternative hypotheses only for uncertainty detection, and ask for confirmation before saving unmatched or uncertain spoken answers. Preserve manual grading and auto-check for matching finalized speech. Reject negated 2025 branches and Congress answers; add synthetic event and transcript regressions. No new service or operating cost.

## Unreleased — clearer setup

- Replace redundant first-time Start practicing action with a two-step setup. Show returning-user resume separately, and present ZIP lookup above manual confirmation with current-answer tools hidden until setup is complete.

## Unreleased — simplified home and required onboarding

- Remove duplicate home actions, repeated branding, explanatory paragraphs, sidebar quick modes and redundant header exam selector on Home. Keep one primary start action and two exam cards with filing dates, question counts and pass thresholds. Other study features remain accessible after setup, and official resources remain in About.

- Choose either civics exam on Home, confirm ZIP/state/district in Settings, and save before entering study modes. New profiles no longer assume California. Returning confirmed users resume normally; legacy progress remains intact. Setup and ZIP remain local to the browser. Prior full regression passed (49074577201); rerunning after homepage simplification.

## Released — ZIP lookup integration

- Restore the hosted ZIP field, use a same-origin Census candidate map, require explicit district selection, preserve manual fallback and existing local launcher. Add coverage validation, source checksum and Congress expiry. Actions run 49073699439 passed six converter tests, Chromium ZIP fixtures and real-source coverage validation. Pages run 49074236779 succeeded; owner confirmed live lookup. See docs/zip-lookup.md.

## 2026-12-12

- Established development instructions, roadmap and release documentation.
- Existing 9.4 baseline includes notebook synchronization, startup officeholder checks, dual-theme branding and the organization Pages deployment with Google verification.
- Added the guided home screen, direct study links, canonical metadata, WebSite markup, social card, favicon, sitemap and crawl rules. Corrected the README URL.
- Added feedback drafting and isolated delivery tests. Private delivery remains disabled.
- Improved First Amendment paraphrases and coordinated rights lists. Low reported recognition confidence now pauses automatic grading for review.
- Added Chromium regression coverage, source research and repeatable Pages checks.

## Voice playback

- Show launcher-only natural voices when the service is available. Distinguish browser voices sharing a URI and keep existing voice preferences readable.
- Added a second US English recording set for previews, Practice and Study Library. Current officeholder answers still use dynamic speech.

- Added an optional comparison page with four locally generated Kokoro samples alongside Original and RMS. No change to voice preferences or default practice playback.

- Restored the original 9.3 recordings as the website default for all study modes and previews. The library reuses matching officeholder clips across both exam versions. Explicit voice and speed choices remain available.

## Natural narration

- Restored Automatic (recommended) with Microsoft Jenny. Natural voices include Jenny, Guy and Aria recordings for static practice and library content. Microsoft Davis appears when provided by the device.
- Added direct voice links and retained Original, RMS, system voices and saved speeds. Unmatched current answers use device speech on the web.

## Native bug reports (released)

- Replace feedback categories and external-form plans with a one-description native report dialog. Cloudflare Worker validates Turnstile tokens and writes only to private D1 storage. Add disclosure and preserve unsent text on errors; local edition copies a draft.
- Configured public endpoint and site key after owner setup. Worker logic passed 16 mocked cases; isolated browser/Worker CI passed.

- Shortened the report dialog warning to one sentence; show an explicit green checkmark after confirmed backend delivery, automatically continue after security verification, and preserve the draft on failure.
- Fingerprinted published feedback scripts and fixed Turnstile initialization using its explicit onload callback; added regression coverage for the real async/ready exception. Production deployment 49072183499 succeeded and the owner confirmed live report delivery in D1 on 2026-12-13 UTC.

- Prepared an additive abuse ledger, rolling per-network submission caps and duplicate detection, transactional persistence, and explicit retry messages. Production migration and live Worker verification pending.
