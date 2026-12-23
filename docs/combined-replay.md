# Step 15.5 — Second recognizer replay

Run `python tools/combined_replay.py` from the repository root with Python 3.10 or newer. Run `python -m unittest discover -s tests -p test_combined_replay.py` to verify routing and cohort separation. Neither command needs a network, model weights, or learner recordings.

## Method

These are paired development trials using the Step 15.4 grader (40ec555). Each engine received the same ordered clips through the local worker in Chromium, CPU WASM, q8. Inference received no prompt or answer hints. The test passed the transcript and review flag into Practice, observed any saved grade, then simulated pressing Check unchanged on nonempty ungraded text. No learner decisions were measured. The primary run is reused from Step 15.4. The second engines ran separately. Routing and sequential delays are reconstructed, not live dual-engine measurements.

The [paired scores](combined-replay.json) retain batch and zero-based position only, with each engine recording [positive outcome, control outcome, warm milliseconds]. A means automatic credit, M means credit only on explicit Check, X means nonmatching transcript and E means empty. No run recorded an automatic miss. The same audio is scored against a separate wrong prompt, so control routing is computed independently. The near batch has only a negative prompt. Its first outcome is ignored.

- Human positives include 16 Free Spoken Digit Dataset samples, 32 Mandarin-accented English test excerpts, 42 audiobook excerpts and 10 Mandarin-accented training excerpts from the Step 15.2 development set. The Mandarin slice overlaps this total. Clips are short excerpts, not complete naturalization interviews.
- The 133 human negative controls reuse 100 positive clips with mismatched prompts and add 33 near misses. Even 0/133 cannot demonstrate a false acceptance rate below 1%. Repeated speakers and prompts further limit generalization.
- Synthetic trials use 24 bundled Jenny and Guy answers with 24 mismatched prompts. No reserved Common Voice or held-out digit speakers were used.

## Routing

1. **Primary** keeps Moonshine Base and its existing retry.
2. **Empty** invokes a second engine only after empty output. This simulation allows ordinary automatic matches on the fallback.
3. **Review** offers a second transcript on all ungraded responses. It never awards extra automatic credit. A learner could choose either transcript to check. The possible count includes any already-correct primary awaiting confirmation. Manual risk counts controls where checking an offered transcript could earn wrong credit.
4. **Automatic** tests accepting an ordinary second-engine match whenever the primary gives no credit. This can override a conflicting transcript. It is an experiment, not a recommended grading rule.

The median extra delay applies only to calls made for positive clips. It excludes microphone capture, download, initialization, user confirmation and any memory pressure from co-resident models. Full separate model bundles include shared runtime assets. Physical devices, WebGPU and browser speech services were not tested.

## Results

The table simulates automatic fallback on all 43 ungraded human positives. It gives a second recognizer permission to override disagreements. Each row kept 0/133 human and 0/24 synthetic automatic false accepts in this sample. Automatic false rejections remained zero because nonmatches stay pending.

| Second engine | Human credit /100 | Pending /100 | Mandarin subset /42 | Synthetic credit /24 | Median extra per call | Separate bundle |
|---|---:|---:|---:|---:|---:|---:|
| None | 57 | 43 | 14 | 22 | — | — |
| Moonshine Tiny | 60 | 40 | 14 | 22 | 152 ms | 54.6 MB |
| Whisper Tiny.en | 65 | 35 | 17 | 24 | 2,417 ms | 66.0 MB |
| Whisper Base.en | 70 | 30 | 19 | 23 | 4,406 ms | 102.1 MB |

Empty-only fallback made 14 calls. Moonshine Tiny recovered zero, Whisper Tiny recovered four (median extra 2,264 ms) and Whisper Base recovered three (4,508 ms). Review-only routing leaves 57 automatic credits. Of 43 pending answers, one already passes on confirmation. With a second transcript available, the total potentially passing on confirmation is four for Moonshine Tiny, nine for Whisper Tiny or thirteen for Whisper Base. No control transcript passed on explicit Check.

Even choosing a passing transcript whenever one exists across all four engines reaches only 72/100 human clips and 19/42 Mandarin clips without edits. This optimistic ceiling applies only to these outputs and this grader. The 90–95% goal requires progress beyond choosing among these transcripts.

Keep Moonshine Base. For device tests prioritize optional Whisper Tiny.en after an empty result, with explicit review and the existing type/retry path. It had the most empty recoveries at about half Whisper Base's extra delay. The difference is only one clip. Do not enable automatic overrides on this evidence.
