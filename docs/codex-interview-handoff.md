# Codex handoff — Update 7: Guided interview simulator

## Start here
Work in ReadySetCitizen/readysetcitizen.github.io. Read AGENTS.md, ROADMAP.md, docs/interview-bank.md and docs/speech.md. Update 6 draft-content PR #12 is merged. Use a fresh feature branch `codex/guided-interview` based on the latest main. Do not overwrite other branches, merge to main or deploy without owner approval. Keep search appearance (9.1) and writing playback latency (11.1) separate. Do not expand the simulator PR to fix the writing delay; investigate audio lifecycle independently and reuse verified fixes later.

## Objective
Implement a realistic, guided first version of a naturalization interview. Reuse the 66 original prompts and 3 fictional profiles in interview/bank.json, and the established 2008/2025 civics, writing, reading, audio and grading features. The bank is a draft: review source notes and clearly mark illustrative wording. No actual eligibility assessment, user immigration documents or sensitive interview records.

## Implementation phases
1. Inspect application routing, mandatory setup gate, storage keys, audio/recognition lifecycle and build/launcher. Identify existing interfaces and tests. Choose a small module architecture rather than rewriting index.html.
2. Add Interview navigation and accessible layout consistent with ReadySetCitizen. Provide fictional profile selection, compact profile reference, short and full guided options, clear setup requirement, progress and exit. Use the conditional fields to decide which follow-up prompts apply.
3. Implement a deterministic session state machine: greeting, simulated oath, application review, optional clarification, civics, reading/writing and closing. Reuse chosen exam version, limits and question banks; never display a pass/fail eligibility prediction. Allow repeat, rephrase, skip, retry, and edit transcript before confirming. Keep coaching separate from scoring.
4. Integrate speech output and user-initiated recognition without collision with existing playback, timers or navigation. Respect voice settings, no unrequested microphone access, typed fallback, no automatic wrong grade for misheard speech. Do not add an AI provider, recording retention, or paid API. Keep actual interview responses in memory only and clear them on exit, reload and new session.
5. Validate both exams, state/district gate, conditional paths for all three profiles, microphone denial/unavailable recognition, cancellation, stale callbacks, mobile 320/390/768/1200 widths, themes, keyboard/focus, local launcher and static build. Verify no interview transcript enters localStorage, progress export, logs, feedback or network requests outside explicitly disclosed browser speech processing. Run all existing regression tests and new unit/UI tests. Do not claim real microphone testing from synthetic events.
6. Update README, CHANGELOG, ROADMAP and interview docs with exact checks, remaining limitations and source review gaps. Open a draft PR with small commits and evidence.

## Hard constraints
Free static GitHub Pages, no paid dependencies, no permanent URL change, no breaking existing progress/backups. Preserve reporting, six-hour publishing workflow, ZIP lookup and Search Console ownership. No real personal details required. Do not add a complex conversational/local-model engine yet; that is Update 8, reserved for Codex after guided flow review. Ask owner before broad architectural changes or new providers.

## Acceptance
The user can complete a guided simulated interview on either exam version, including profile-dependent follow-ups, typed fallback and separate practice feedback. Speech and playback stop when leaving. Both test suites and privacy checks pass. Real-device testing and remaining official source/video review are separately disclosed. Keep the PR draft until reviewed.
