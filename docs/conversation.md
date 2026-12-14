# Update 8 · Conversational practice

[Desktop](conversation-setup.png) · [Mobile](conversation-mobile.png)

The original Guided flow remains the default. Choose a fictional profile and short or full length. Realistic and Challenging use the selected exam and the existing reading and writing exercises. Confirming an answer advances directly in those modes, except for reading self-assessment and a single opportunity to clarify an unmatched profile fact. Review missed items at the end. Challenging also varies wording and includes more follow-ups in short sessions. N-400 focuses on a fictional application. English covers everyday topics and vocabulary. Both focused modes omit the exam and keep immediate coaching.

Check **Read each question aloud** for automatic interviewer narration. Use the Practice voice and speed controls to choose a voice. The microphone always requires a separate action. In conversational dialogue, type or say “Please repeat”, “Slower” or “What do you mean?” and confirm. Slower playback carries into the next two questions. Study items keep their normal grading and explicit playback controls.

## Design and privacy

The browser loads the interview code only on entry. A local planner reuses the reviewed structure of the draft bank, existing voice clips and exam limits. A follow-up requires both an applicable scenario and a matching confirmed parent answer. Skipping or contradicting a trip suppresses its details. A brief explanation of obeying the law can trigger a request for elaboration. A missed profile match triggers a slower rephrasing once. This is bounded dialogue. It cannot interpret arbitrary language, decide eligibility or assess an accent. Wording, the exercise order and the fictional histories are illustrative.

The session keeps branch IDs and counts. Review notes use only fictional facts and study content. The app does not persist interview answers, add them to bug reports or send them to a model. Browser recognition can process audio remotely. Use fictional information or type. Browser audio restrictions may require pressing Listen.

## Comparison and checks

Run `node tests/interview-benchmark.mjs` for the offline request experiment. Initial explicit rules recognized 24 of 30 synthetic examples. Adding a tiny local nearest-example classifier gave 22 of 30 and misinterpreted four ordinary answers as commands. After adding common request phrases, the rules matched all 30 and the hybrid matched 26. These are development fixtures used for tuning, not independent accuracy estimates. On Node 24 Linux, 95th-percentile batch means were about 4 and 7 microseconds per text respectively over 1,000 batches. These timings exclude voice and rendering. Keep explicit rules for predictable behavior. No model download, WebGPU or paid inference is needed. Larger generative models were not benchmarked.

The extra conversation module is about 5 KB uncompressed. A Node heap comparison after garbage collection with 1,000 retained full Challenging sessions for sample C, 20 study placeholders and a shared bank estimated about 11 KiB per plan and session, excluding the page, voice and shared data. Measure on phones separately.

Run the [existing suite](interview-bank.md#reproduce-the-checks). The Node interview tests include 144 combinations of fictional profile, exam, length, mode and response behavior. Chromium exercises follow-up inclusion, contradiction, correction, spoken command handling with simulated speech output, opt-in pacing, four widths and answer isolation. The launcher allowlist includes the new module. Real speech recognition, Windows and other browsers, accessible technology, pronunciation and the outstanding official source review still require validation. The local federal refresh returned HTTP 403.
