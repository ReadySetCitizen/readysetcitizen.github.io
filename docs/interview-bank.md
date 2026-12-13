# Interview bank — Update 6 (draft)
 
Review date: 2026-12-13 UTC. 66 original prompts and 66 rephrasings; 3 fictional profiles; 11 categories. No production UI or microphone integration in this branch.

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
Structural and condition tests included; full source-page and demonstration review, independent content review, privacy review, actual guided UI integration and real-device testing remain. Some prompts intentionally practice vocabulary rather than directly matching a form item. Do not label as official wording, comprehensive N-400 coverage or actual interview transcript. 

## Follow-up review, 2026-12-13
The indexed official [N-400 form listing](https://www.uscis.gov/node/41239) lists edition 01/20/25; direct page retrieval returned an access error. Indexed [Policy Manual E.2](https://www.uscis.gov/policy-manual/volume-12-part-e-chapter-2) text supports ordinary comprehensible English, minor language errors, and repeating/rephrasing questions; it does not support claiming that this simulator can determine an applicant's actual outcome. The official [educator resource](https://www.uscis.gov/citizenship/educators/prepare-students-interview-and-test) describes practicing N-400 review as speaking practice. A complete live policy review and watching the demonstration series remain open. Actions run 49086190386 passed structural and regression tests. The bank remains draft instructional content, not an official question list or production feature. The implementation handoff is in `docs/codex-interview-handoff.md`.
