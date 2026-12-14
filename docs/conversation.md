> Historical reference only. The owner retired Interview simulation on 2026-12-14. Do not implement or restore these plans. The code, recordings, guide and tests have been removed; Git history preserves the earlier work.

# Update 8 · Conversational practice

[Desktop](conversation-setup.png) · [Mobile](conversation-mobile.png)

Interview has one complete experience. Choose a fictional applicant and Short or Full length, then select Start interview. The realistic planner includes conditional application follow-ups, the selected civics exam, reading and writing. Every confirmed answer gets immediate coaching and an explicit Next question action. Reading remains self-reviewed. Practice progress is separate.

Questions play automatically after Start, Next and rephrasing. Confirming an answer reveals and speaks only curated model responses, fictional facts or accepted study answers. Learner transcripts never go to synthesis. Listen repeats the question; Listen to model answer repeats feedback; Stop cancels playback. Practice voice and speed settings apply. Unsupported or blocked audio leaves text and Listen available. For the fixed practice promise, repeat the original wording and practice “Yes, I do.” This training phrase does not describe an official USCIS wording requirement.

Speak your answer, Finish speaking and Cancel reuse Practice SVG buttons and styles. The microphone starts only on request, uses the selected Practice input and quiet pause, and leaves a single editable transcript for confirmation. Cancel restores the text from before recording. Late recognition and playback callbacks are guarded after stopping, navigation or question changes. Type or say “Please repeat”, “Slower” or “What do you mean?” and check the answer to request clarification. Slower playback carries into the next two questions.

## Design and privacy

The browser loads the interview code only on entry. A local planner reuses the reviewed structure of the draft bank, existing voice clips and exam limits. A follow-up requires both an applicable scenario and a matching confirmed parent answer. Skipping or contradicting a trip suppresses its details. A brief explanation of obeying the law can trigger a request for elaboration. Unmatched profile wording gets a gentle fictional reference and an Edit or retry option. This is bounded dialogue. It cannot interpret arbitrary language, decide eligibility or assess an accent. Wording, the exercise order and the fictional histories are illustrative.

The session keeps branch IDs and counts. Review notes use only fictional facts and study content. The app does not persist interview answers, add them to bug reports or send them to a model. Browser recognition can process audio remotely. Use fictional information or type. Browser audio restrictions may require pressing Listen.

## Comparison and checks

Run `node tests/interview-benchmark.mjs` for the offline request experiment. Initial explicit rules recognized 24 of 30 synthetic examples. Adding a tiny local nearest-example classifier gave 22 of 30 and misinterpreted four ordinary answers as commands. After adding common request phrases, the rules matched all 30 and the hybrid matched 26. These are development fixtures used for tuning, not independent accuracy estimates. On Node 24 Linux, 95th-percentile batch means were about 4 and 7 microseconds per text respectively over 1,000 batches. These timings exclude voice and rendering. Keep explicit rules for predictable behavior. No model download, WebGPU or paid inference is needed. Larger generative models were not benchmarked.

The extra conversation module is about 5 KB uncompressed. A Node heap comparison after garbage collection with 1,000 retained full Challenging sessions for sample C, 20 study placeholders and a shared bank estimated about 11 KiB per plan and session, excluding the page, voice and shared data. Measure on phones separately.

Run the [existing suite](interview-bank.md#reproduce-the-checks). The Node interview tests include 144 combinations of fictional profile, exam, length, mode and response behavior. Chromium exercises follow-up inclusion, contradiction, correction, spoken command handling with simulated speech output, automatic prompt/model narration, autoplay denial, unsupported speech, cancellation and late callbacks, four widths and answer isolation. The launcher allowlist includes the planner, view and coaching modules. Run `python3 tests/interview_visual.py` for 16 screenshots across both themes and 320/390/768/1200 px, plus shared control style assertions. Real speech recognition, Windows and other browsers, accessible technology, pronunciation and the outstanding official source review still require validation. The local federal refresh returned HTTP 403.
