# Speech and grading baseline

Run `python tests/speech_baseline.py` with Python 3.10+, Playwright and Chromium at `/usr/bin/chromium`. The test loads local HTML with intercepted requests. It calls the same civics grader as Practice using synthetic transcripts. It never opens a microphone. The exit code guards against **new** clear-answer regressions. Inspect the printed mismatches for existing problems.

On the initial b84bef1 grader, 21 of 25 clear examples matched the expected verdict. Question 6 (2008) rejected “The freedom to speak” and “The right to speak freely” but accepted “The First Amendment forbids speech.” Question 65 (2025) rejected “Freedom of speech, religion and assembly.” All three simulated unclear transcripts received false. These are deliberately challenging examples, too few to estimate population accuracy. They measure neither transcription quality nor actual accent performance.

## Candidates and tradeoffs

- [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) is the current path. A browser may use a remote recognizer. Test availability, local processing and phrase biasing separately. Never bias recognition toward a correct answer. The existing quiet detector monitors sustained activity and the app guards interim results and recognition gaps. Finalized text alone can still be wrong.
- [Whisper](https://github.com/openai/whisper) tiny.en and base.en are candidates for optional local English recognition. Evaluate quantized models through [Transformers.js](https://huggingface.co/docs/transformers.js/en/index) with [ONNX Runtime Web](https://onnxruntime.ai/docs/get-started/with-javascript/web.html). Test WebGPU and CPU/WASM separately. Weight downloads, memory, operator support and slow phones may outweigh potential accuracy gains. Keep models off the default load path.
- [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) could suggest similar accepted phrases. Similarity alone misses negation, wrong quantities and repeated concepts. Prefer explicit rules for numbers, names and required answer counts. Compare paraphrases against deliberately wrong near matches. Preserve manual correction and typed answers.
- A hybrid could use local activity detection, optional local transcription and deterministic grading. Let users choose an alternate recognizer explicitly before any audio leaves the device. No new service, model download, analytics or operating charge is enabled by this research.

## Next experiment

1. Use a consented, anonymized test corpus or synthetic clips with human-checked transcripts. Include different accents, room noise, hesitations and short pauses. Keep recordings and transcripts outside source control. Require approval before sending any personal data to a new service.
2. Compare browser defaults, contextual recognition, and local models on the same clips. Hold speakers out of tuning. Report word error rate, critical name and number errors, early cutoffs and retry rate per condition. Record browser, OS and device, cold download bytes, peak memory, CPU/GPU usage, and median and p95 end-of-speech latency. Test denial, offline and unsupported devices with typed fallback.
3. Score reviewed transcripts and recognizer output separately. Track false accepts, false rejects and clarification frequency. Ask for repetition or editable confirmation on uncertainty before saving a knowledge mistake. Test that no attempt is recorded during clarification. Keep optional speaking advice separate from civics scores and avoid eligibility predictions.

A [synthetic CPU candidate screen](local-speech-benchmark.md) has now run on bundled study recordings. No real-speaker/browser acoustic comparison or model selection has been completed.

## First rule changes

The updated suite requires every clear example to pass, including added duplicate and denial controls. The 2008 grader recognizes “freedom to speak” and “right to speak freely”. The 2025 grader counts shared-prefix lists once per right. Reported final confidence between zero and 0.6 now triggers review before automatic grading. This provisional threshold is uncalibrated across browsers. Zero or missing confidence retains prior behavior. Ambiguous text alone still produces false in the binary grader, so missing confidence can still lead to mistakes. Keep manual correction available.

## Update 4 — original voice review policy (superseded for Practice)

Research decision: retain the existing Web Speech recognizer for default use. MDN documents on-device processing via processLocally, available() and install(), but support varies across browsers and language-pack installations; do not silently switch to a remote service if a future local option fails. Transformers.js documents a Whisper tiny.en WebGPU example and warns of device/browser differences. A quantized local Whisper experiment remains optional and must measure actual recognition accuracy, download size, memory and latency before inclusion. References: https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition ; https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API ; https://huggingface.co/docs/transformers.js/guides/webgpu . A [synthetic CPU screen](local-speech-benchmark.md) is now available; real-speaker/browser acoustic benchmarks remain open.

This change asks the existing recognizer for up to three alternatives. The primary transcript is always retained; alternate hypotheses never substitute a correct answer. A finalized alternate that changes the grading verdict triggers manual review. Alternatives are considered one segment at a time, with bounded work and retained variants across restarts. Low nonzero confidence, incomplete or interrupted text, previously entered text, no new speech, and unmatched transcripts require review. Auto-check is still available for matching finalized primary answers without observed uncertainty. Some browsers supply no alternatives or usable confidence, so this cannot eliminate false accepts. A user can confirm an actual incorrect response with Check answer, correct a transcription, cancel or retry; only an explicit check or reliable auto-correct saves progress. Typed grading is unchanged except for negated 2025 branch/legislature answers.

Synthetic events exercise both tests and do not establish acoustic accuracy. Verify on real microphones, accents and browser/device combinations before claiming recognition gains. No new provider, paid API, recordings, model weights or data collection introduced.

## Update 5 — all-bank grading coverage

A source-level audit of all 228 bundled civics questions exercised 689 accepted-answer cases (every listed single answer and cyclic multi-answer combinations). Baseline: 682/689 matched; seven failures were six printed word-and-digit numeric answers and one parenthetical Oath of Allegiance answer. Updated grader matched 689/689 in the isolated JavaScript audit; expanded 49-case targeted challenge audit also passed. Browser CI independently exercises actual application functions, empty/unrelated answers and duplicate-only lists. The current-answer profile in the tests is a fixed historical fixture, not a claim about current officeholders.

Changes: exact numeric word/digit equivalence without accepting contradictory quantities; selected paraphrases for representation, voting, rights and allegiance; reject West Virginia as an original state in both banks; reject denied rights; require actual full name or surname rather than accepting any first name with the correct surname. Preserve manual overrides and the conservative speech review. This is deterministic matching, not a general semantic model. No changes to the official-answer banks, no new provider, and no extra operating cost. Synthetic coverage is not a population accuracy estimate. Broader independently labeled wrong answers, accent/device testing and current content source audit remain necessary.

## Writing playback latency — Update 11.1 (owner report)
When answering writing questions quickly, pressing Next, and immediately listening to the next sentence, playback sometimes takes about 1–5 seconds to start. This is a user-observed latency, not a measured benchmark. Investigate the existing warmAudio/preloadCurrent, stopPlayback and playMedia paths, including browser and optional local neural fallback. Compare cold and warm bundled playback, log click-to-playing timing in a synthetic test, and check actual first audible output on a real device. Preserve manual Listen, selected speed/voice, cancellation, navigation and privacy. Do not preload an entire audio library or add a paid service. Aim for p95 below 500 ms for warm bundled playback on a documented reference device; measure before choosing a fix. Complex lifecycle refactoring belongs in Codex, on a separate branch from the interview simulator.

## Microphone capture follow-up

Practice and Interview use a single microphone track for recognition on supported desktop Chromium 135+ with the existing input preference. The track requests echo cancellation, noise suppression and automatic gain control. Practice shares it with its silence meter. Other browsers use native recognition with system default input. Choose **Practice → Microphone settings** to test a headset. A change in the transcript now extends the Practice quiet timer even when the meter missed a quieter phrase.

Practice requests a single transcription. With Auto-check off, the field remains editable. Continue speaking appends words, while Speak again replaces the answer and Cancel restores the prior text. No alternative is selected based on a known correct answer. Interview now accepts multiple recognition segments, shows partial text and offers Finish speaking before confirmation. It uses the Practice quiet pause and caps each microphone turn at one minute.

No speech engine or grading thresholds changed. Browser speech processing may be remote. No recordings are added to the site. Run the speech review and interview tests for synthetic recognition events. A separate Chromium check with a simulated input playing a bundled study clip verified one shared live track, all three processing flags, sound detection, and release on finish and cancel. The recognizer was mocked. Real device and word error rate comparisons remain open.

## Hands-free Practice checking

With Auto-check enabled, a quiet pause or Finish & check grades the primary transcript once, using the same civics grader as the button. A mismatch, low confidence, an alternate transcription or continued dictation no longer requires confirmation. If the service ends with provisional words, the displayed text can be graded. Misrecognition can therefore put an answer in the mistake notebook. Use Change to correct or Change to incorrect to update the same attempt. Practice no longer displays alternative guesses or a correction prompt. Turn Auto-check off for editable review before grading.

No new speech, cancellation and recognition errors do not score. Interview retains its separate confirmation step. Run `python3 tests/speech_review.py` to exercise the timer on both exams with simulated recognition events.

## New owner-reported Practice issues (4.1, 5.1, 11.2)
See [Practice and setup follow-ups](practice-followups.md) for the 22 transcript observations, accent-inclusive benchmark requirements, grading safety controls, and opt-out automatic narration on Next. The reports are text-only; acoustic evidence and diagnosis are pending. The most difficult recognition and playback work is assigned to Codex. Interview is retired; historical Interview references above are not active assignments.


### Quiet pause preference refinement
Owner requested a two-second default for Auto-check, with the 12-second option removed and 8 seconds retained. New settings offer 1, 2, 4, 5 and 8 seconds. Previously saved supported preferences (including disabling Auto-check) are preserved; a saved 12-second value falls back to 8 seconds. This changes only the quiet-pause preference, not the transcription, silence detector, grading or error timeouts. Synthetic speech tests verify the default, saved preferences, legacy fallback and captured session pause; real-device accent and silence benchmarking remain pending.

## Speech grading safety follow-up

Auto-check now saves only a matching finalized primary transcript without observed low nonzero confidence (below 0.6), provisional words, an interruption message or previously entered text. Other transcripts remain editable with a visible “No grade was saved” message. Check answer explicitly confirms the displayed text; retries and manual grade overrides remain available. The threshold is provisional, not calibrated across accents or browsers. Missing/zero confidence does not independently prevent a finalized match from auto-checking. A false match in the deterministic grader can still be accepted.

All 22 owner observations are retained as candidate-question grading fixtures in tests/grading_coverage.py, including the repeated report. Exact original question IDs remain unknown. These fixtures reject the displayed text, without inventing phonetic aliases or modifying genuine 99/445. The amendment observation is treated conservatively as an unclear transcript, not an accepted paraphrase. The colony-count false accept was reproduced and fixed for both banks; Broadway to did not reproduce as correct for the candidate WWII question. Tests exercise cumulative callback replacement, interim revision, repeated numeric text, cancellation and confidence across restarts. Repeated callbacks do not append the same final result; an engine emitting repeated words in distinct results is retained for review, not silently repaired.

PR #30 ran no acoustic benchmark and changed no recognition engine. A subsequent [synthetic CPU screen](local-speech-benchmark.md) now compares three local candidates; the website recognizer remains unchanged. Browser-default versus optional local Whisper tiny/base testing still requires consented held-out speakers, human-checked references and reference devices. The existing candidate/tradeoff and experiment sections remain the benchmark protocol. Do not interpret transcript regression results as recognition or accent accuracy. No audio was collected, retained, sent to a new provider or committed; storage keys, backups and existing progress are unchanged.

## Practice audio implementation — Updates 11.1 / 11.2

See [Practice audio](practice-audio.md) for default-on Next narration, saved opt-out, bounded next-recording preparation, immediate bundled launcher fallback, cancellation/microphone exclusion, measured browser timings and remaining real-device acceptance checks. This change does not switch speech recognition engines or grading.

## Update 13 — browser compatibility

The reported Opera GX failure was not reproduced on the original machine. Check the actual speech constructors and secure context. A working microphone alone does not imply a working speech service. When recognition is unavailable, hide unusable recording controls, retain Test mic and offer the answer field. Device dictation requires the user to invoke the system shortcut and may involve a network service. The app cannot start it. No new model or speech provider is included.

Run tests/cross_browser.py for both banks with recognition absent and tests/speech_review.py for synthetic service denial, language, network and microphone failures. On Opera GX, test site permissions, Test mic and the dictation handoff. Verify Windows + H with the answer field focused and try the same input in Chrome. Check editing, manual grading and that a service error alone never records a miss.

## Microphone levels

The settings test samples a 1024-sample window every 50 ms for 6.5 seconds. Only levels and clipping flags are accumulated in memory. The sixth strongest level discounts brief peaks. Compare it with the 15th percentile after a brief pause. This is a signal check and cannot identify spoken words. Browser recognition still handles transcription separately.

Practice uses the same offset-corrected RMS measurement. After a quiet baseline it can detect softer starts. A nearly constant two-second window can reset a stuck speech indicator. Test with a fan, a headset and a built-in mic, including soft and sustained vowels. Confirm the chosen pause still works. Synthetic checks in tests/speech_review.py cannot establish accuracy across accents.

## 14.1 Real-speaker baseline

Open [Speech check](https://readysetcitizen.github.io/speech-check.html?engine=browser) and dismiss the welcome notice if shown. Each speaker should opt in personally. Browser speech services may process audio remotely. Use only printed phrases. The page keeps counters in memory and clears results on close. Do not collect identity, recordings or raw transcripts.

Run once in a quiet room and once with typical background sound on the same device. Use normal speed. Start each phrase manually, wait for Listening, read it once and press Done speaking. Count misrecognitions and missing final words. Retry only for interruptions or reading slips. Record service failures separately. Note browser version, microphone type, room condition and the four totals before closing. Invite speakers with varied accents and report each run separately.

The check uses Practice's en-US browser settings and primary final results, with manual stopping to isolate recognition from pause timing. Phrase matches allow punctuation, case and selected number formats. This is phrase accuracy, not word error rate. Three names check transcription only. Seven correct and two intentionally wrong examples use the civics grader. Missing finals count against phrase accuracy and are excluded from grading denominators. These outcomes measure what the grader would accept, not automatic saving. A zero denominator means no measurements.

Repeat under matched conditions for any future candidate. Compare misses and false accepts separately. Never add misheard phrases to the answer key based on this exercise. The automated run uses mocked recognition only.

## On-device civics answers

On supported HTTPS devices, the first Speak in civics downloads Moonshine (about 89 MB) and continues to microphone access if the same question is still active and unchanged. Typing and page visits alone start no first download. Only software files are cached by the recognizer. Saved files are verified on reuse. If missing, use Microphone settings to reload. Browser speech is a remembered alternative that may process voice online. Local failures never switch providers automatically.

Moonshine uses the selected microphone, a 15-second limit and the existing quiet pause. Finish manually if a quiet voice does not trigger the countdown. Answers at the time limit and mismatches stay editable. Cancel releases the microphone. No expected answer is passed to the model. For offline recognition keep the loaded tab open. This does not make the whole site offline-capable.

Short words can start the pause after two consecutive input frames followed by a clear drop. Browser speech-end events can also start the pause when no transcript or meter activity arrived. Finishing requests the real transcript. Audio levels alone cannot supply an answer or earn credit.

For automatic single-digit questions, browser speech uses one utterance and keeps a withdrawn draft for review without grading it. Moonshine requests less filtering on these questions. If a short clip returns an empty string, Moonshine tries once with extra silence on the same device. Any retry transcript requires manual review. No number is inferred from the question.

### Early transcription and optional drafts

After about 320 ms of quiet, automatic mode starts processing a snapshot. Speaking again invalidates it. The selected quiet pause still controls checking. When a compatible desktop browser offers speech recognition from a microphone track, you may enable live drafts under Microphone settings. This sends microphone input to the browser recognizer, which may process it online. This checkbox starts off on every load. Local-only mode never starts the browser recognizer. The browser draft can appear before the local result. Browser-only fallback text and conflicting final transcripts require review. Cancel and navigation stop both inputs.

## Civics answer evaluation

Practice normalizes a comparison copy of the transcript. The original stays editable. A fresh, final, confident match can earn automatic credit. A conflicting value or name can be classified as incorrect, but speech errors still get a chance to review before any miss is saved. Uncertain results include unclear quantities, alternative guesses and similar names. The similarity check compares spelling and a consonant key only after ordinary grading fails. Confirmation checks the visible words with the normal grader. Editing and retrying save no grade.

Run `python tests/grading_coverage.py` for all 228 questions (739 accepted variants, 785 negative controls). Run `python tests/civics_evaluation.py` for targeted text, classification and narrow-screen confirmation checks. To compare an older page, set GRADER_SOURCE to its HTML path. This reports differences without requiring the older version to pass new assertions. Timing is mean in-page evaluation time over 20 passes, excluding recognition and interaction.

The targeted suite deliberately includes previous failures. Against 99b4d54, valid matches moved from 36/45 to 45/45 and incorrect matches from 24/74 to 0/74. A typed submission would reject 9/45 valid cases before and 0/45 after. For fresh confident speech these would instead go to review. Total review on these mixed controls moves from 59/119 to 74/119 because more incorrect answers are intercepted. These are regression cases, not an estimate of learner accuracy.
