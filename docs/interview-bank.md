> Historical reference only. The owner retired Interview simulation on 2026-12-14. Do not implement or restore these plans. The code, recordings, guide and tests have been removed; Git history preserves the earlier work.

# Interview bank — Update 6 (draft)
 
Review date: 2026-12-13 UTC. 66 original prompts and 66 rephrasings; 3 fictional profiles; 11 categories. The Update 7 draft adds a guided practice UI below.

## Source review
Accessible indexed PDF text and selected page images confirmed the **01/20/25** edition of the [N-400 form](https://www.uscis.gov/sites/default/files/document/forms/n-400.pdf) and its [instructions](https://www.uscis.gov/sites/default/files/document/forms/n-400instr.pdf). The [USCIS March 8, 2025 edition announcement](https://www.uscis.gov/forms/forms-updates?items_per_page=100&page=1) identifies that edition. Do not infer that no later edition exists if the live form page cannot be retrieved. Direct full policy/FAQ page retrieval remained blocked; reviewed official indexed excerpts instead. The [video series listing](https://www.uscis.gov/citizenship/find-study-materials-and-resources) was located, but the actual videos were not watched. No actual interview transcripts were used.

| Topic | Reference and decision |
|---|---|
| Identity | Part 2; add nationality and other-name follow-up. No actual identifiers, SSNs or A-numbers. |
| Residence | Part 4; fictional move history only. |
| Family | Parts 5–6; clarify children under 18 for Part 6; spouse prompts only when married in the scenario. |
| Employment | Part 7; work or studies, including previous employment. |
| Travel | Part 8; use fictional five-year general-provision scenarios, not a blanket rule for all applicants. |
| Additional information | Part 9; correct overly narrow prompts and add vocabulary on taxes, official statements, convictions, deportation and oath-related language. These are illustrative and not complete legal questions. No eligibility verdict. |
| Interview conduct | [Policy Manual Vol. 12, B.3](https://www.uscis.gov/policy-manual/volume-12-part-b-chapter-3), [E.2](https://www.uscis.gov/policy-manual/volume-12-part-e-chapter-2), [FAQ](https://www.uscis.gov/citizenship/learn-about-citizenship/commonly-asked-questions-about-the-naturalization-process). Indexed excerpts support application discussion and meaningful ordinary English; repetitions/rephrasing are allowed. |

## Guided simulator implementation contract (Update 7)
1. Add an explicit Interview entry. Choose a fictional profile and show a compact reference card. Never collect actual immigration information. Make clear that this is a practice interview, not USCIS.
2. Build a deterministic session from applicable prompt IDs. Include greetings, simulated oath, fictional application questions, clarification and closing. Allow repeat, rephrase, skip, and exit. Offer a shorter path, not a forced exhaustive questionnaire.
3. For profile facts, use typed/manual confirmation and conservative matching for dates, numbers, names and yes/no. Do not apply the civics grader to open conversation. For simulation prompts, allow self-review of comprehension without deciding whether a response is favorable.
4. Reuse both existing civics banks and selected exam thresholds; reuse reading/writing examples. No fabricated official passing result for interview conversation or eligibility. Preserve all existing storage and progress. Default to memory-only interview state; clear on exit or reload. No interview transcript persistence, audio recording retention, new third-party services, or transmission of real application information.
5. Use the existing voice provider only with its disclosures and affirmative user action; typed fallback always available. Speech review must not automatically penalize transcription uncertainty. Keep profile fields visible or reveal on request. Accessibility and both themes required.

## Release gate
Structural and condition tests included; full source-page and demonstration review, independent content review, independent privacy review and real-device testing remain. Some prompts intentionally practice vocabulary rather than directly matching a form item. Do not label as official wording, comprehensive N-400 coverage or actual interview transcript.

## Follow-up review, 2026-12-13
The indexed official [N-400 form listing](https://www.uscis.gov/node/41239) lists edition 01/20/25; direct page retrieval returned an access error. Indexed [Policy Manual E.2](https://www.uscis.gov/policy-manual/volume-12-part-e-chapter-2) text supports ordinary comprehensible English, minor language errors, and repeating/rephrasing questions; it does not support claiming that this simulator can determine an applicant's actual outcome. The official [educator resource](https://www.uscis.gov/citizenship/educators/prepare-students-interview-and-test) describes practicing N-400 review as speaking practice. A complete live policy review and watching the demonstration series remain open. Actions run 49086190386 passed structural and regression tests. The bank remains draft instructional content, not an official question list or production feature. The implementation handoff is in `docs/codex-interview-handoff.md`.

## Update 7 draft

[Desktop setup](interview-setup.png) · [Mobile interview](interview-mobile.png)

The Interview route uses the existing confirmed exam and location gate. The browser loads the module and draft bank on entry. The short path includes the main application topics, selected conditional follow-ups, three civics items and one reading and writing exercise each. Full mode follows every applicable bank prompt, including sensitive vocabulary for self-review. The order is an example. The three people and their histories are fictional. Two rephrased questions now keep the original yes/no meaning and the travel follow-up no longer assumes another trip.

The session planner receives a shuffled copy of each study list. Civics uses the learner's selected exam and configured location, independent of the fictional residence. It omits unavailable current answers. Full mode ends civics at 6 correct or 5 incorrect within 10 for 2008, or 12 correct or 9 incorrect within 20 for 2025. Skips consume a slot without a grade. Reading is self-assessed. Writing compares normalized sentences and ends at one match or three attempts in full mode. Profile comparisons accept exact facts and limited variations in dates, numbers and punctuation. Unmatched wording is for review. Conversation and sensitive questions get coaching only.

The interview uses the voice and speed chosen in Practice. Automatic uses Jenny. The 396 static MP3s are the two public wordings of 66 prompts recorded with the same Microsoft Jenny, Guy and Aria voice IDs as the study packs. No generation service runs during practice. When wording changes, update the corresponding clips and check pronunciation. Other voice options for interview dialogue rely on available browser speech. Text and writing hints work without audio. The microphone is optional and browser recognition can process audio remotely. It fills an editable answer and never advances a step. Only public prompt text is narrated. The interview keeps counts in memory, replaces the answer field between prompts and clears the session on navigation, restart or page exit.

### Reproduce the checks

Run from the repository root using Python, Playwright with Chromium, and Node as in the Ubuntu 24.04 workflow.

```sh
python3 build.py
python3 -m http.server 3151 --bind 127.0.0.1 --directory _site
# In a second terminal
export TEST_URL=http://127.0.0.1:3151/
python3 -m unittest discover -s tests -p 'test_*.py'
node tests/interview.mjs
node tests/bug_worker.mjs
for test in zip_lookup onboarding speech_baseline speech_review grading_coverage feedback recordings officials review site playback interview; do
  python3 "tests/$test.py" || exit 1
done
```

Local regression checks covered both exam thresholds, 1,207 civics grading cases, progress, notebook, ZIP, onboarding, speech, recordings, feedback and Worker fixtures. The local build produced a 33,585-area ZIP index and preserved the verification file. The federal USCIS feed returned HTTP 403. The source pages in the bank also returned 403. This run cannot establish federal answer freshness or confirm the current form edition.

Before release, review the content and audio, complete official source and demonstration checks, and test real microphones, assistive technology, Windows and other browsers. Synthetic events test application behavior only. No live report was submitted and production Worker quotas remain unverified.

Local Update 7 checks passed for all three profiles, both exam versions, early stops, retry, skip, keyboard entry, light and dark layouts at 320/390/768/1200 pixels, storage refusal, microphone denial, stale callbacks, transcript isolation and clearing. Chromium played all three greeting voices on the static build and Python launcher on Linux. FFmpeg decoded all 396 clips. These checks do not evaluate accent recognition or pronunciation.
