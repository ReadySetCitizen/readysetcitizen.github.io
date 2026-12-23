# Phase A release review

This branch includes #55 and the current main baseline 99b4d54. The fallback simulations in #56 and device harness in #57 remain outside this release. Moonshine Base, reading and writing thresholds, backup format and local progress keys are unchanged. Speech similarity alone cannot award credit. The learner can review, edit or retry uncertain speech without a saved grade.

## Civics and narration

USCIS returned 403 for the booklets and federal update feed. The independent answer fixtures use public copies of the USCIS [2008 test, revision 08/21](https://github.com/kornatskyi/civics-test-prep/blob/HEAD/db/OoC_100_Questions_2008_Civics_Test_V1.pdf) and [2025 M-1778, 09/25](https://github.com/nguyenhuulong2222/language-lab/blob/HEAD/data/sources/uscis-2025-civics-128.pdf). Their respective SHA-256 digests are `1f47f0e2237fd34ac9e82513bd7cae5d5f380ac5bf1e6ec58f7c956b5f41562d` and `f280608c0fb6dc1eba344b4746a7ba52d02fe411fba30cedd4371819f0abe11c`. A second [2025 copy](https://github.com/Baylo1/civics-test-study/blob/HEAD/2025-Civics-Test-128-Questions-and-Answers.pdf) yielded identical extracted text. Check for subsequent revisions and verify current officials before release.

The audit matched numbered answers for 210 fixed items, including optional wording and distinct multi-answer combinations. The 18 location or current-answer questions use fixed historical profile fixtures. These test matching, not incumbent accuracy. Each inner list in tests/uscis-variants.json is one concept. Alternative forms do not satisfy multiple required answers. The audit exercises combinations in listed order and selected paraphrases, not every possible spoken permutation. Run `python tests/grading_coverage.py` for all 228 questions (4,408 valid cases, 800 exclusions). Q94 now accepts saved and preserved. The three updated recordings splice the corresponding same-voice 2008 Q75 introduction and Lincoln alternatives into the longer 2025 narration at sentence pauses.

Run `python tests/phase_a.py` for both empty notebook groups at 320 and 1280 pixels. Chromium measured 9.07:1 dark and 6.06:1 light. See [ZIP verification](zip-lookup.md) for term boundaries, sources and manual fallback.

## Independent validation

The reserved Step 15.1 clips were used once for evaluation, without tuning. The existing Moonshine Base q8 worker ran in Chromium WASM using decoded clips, without microphone capture. The grader snapshot was #55. The tested numeric prompts are unchanged in Phase A. Only aggregate results are included.

- Common Voice scripted English, 80 reserved speakers and sentences selected by the frozen ID order. Normalized exact match was 38/80 (47.5%). Word error rate was 140 edits across 719 words (19.5%). Three outputs were empty. Median processing was 1.05 seconds.
- Free Spoken Digit Dataset, both reserved speakers, all 1,000 clips. Normalized exact match was 651/1,000, including 126 empty outputs in the denominator. Median processing was 0.46 seconds. Of 400 valid answers for 2, 4, 6 and 9, 285 earned automatic credit (71.25%) and 115 required review or retry. No automatic misses were saved. One further answer would pass unchanged on explicit Check. No automatic credit on 1,000 mismatched digit prompts (Q22 except Q26 for two).

These are transcription and narrow numeric grading checks. The controls reuse two speakers and two wrong prompts. They cannot establish 90–95% accuracy or below 1% false acceptance on real citizenship interviews. Future independent tests need fresh recordings.

## Opera GX

[Opera microphone controls](https://help.opera.com/en/latest/web-preferences/#microphone) govern audio capture. Native speech recognition is a separate capability. Chromium testing with both recognition constructors unavailable retained Moonshine and typing. Actual Opera GX was unavailable. On a physical installation, check OS and site microphone permissions on HTTPS, the selected input, microphone meter, first model load, recording, stop, review, retry and denied permission. Check that capture stops and typed answers remain available. No browser identity overrides or permissions bypasses were added.
