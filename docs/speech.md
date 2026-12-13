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

No acoustic comparison or model selection has been completed.

## First rule changes

The updated suite requires every clear example to pass, including added duplicate and denial controls. The 2008 grader recognizes “freedom to speak” and “right to speak freely”. The 2025 grader counts shared-prefix lists once per right. Reported final confidence between zero and 0.6 now triggers review before automatic grading. This provisional threshold is uncalibrated across browsers. Zero or missing confidence retains prior behavior. Ambiguous text alone still produces false in the binary grader, so missing confidence can still lead to mistakes. Keep manual correction available.

## Update 4 — conservative voice review (December 2026)

Research decision: retain the existing Web Speech recognizer for default use. MDN documents on-device processing via processLocally, available() and install(), but support varies across browsers and language-pack installations; do not silently switch to a remote service if a future local option fails. Transformers.js documents a Whisper tiny.en WebGPU example and warns of device/browser differences. A quantized local Whisper experiment remains optional and must measure actual recognition accuracy, download size, memory and latency before inclusion. References: https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition ; https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API ; https://huggingface.co/docs/transformers.js/guides/webgpu . No acoustic benchmarks have been completed.

This change asks the existing recognizer for up to three alternatives. The primary transcript is always retained; alternate hypotheses never substitute a correct answer. A finalized alternate that changes the grading verdict triggers manual review. Alternatives are considered one segment at a time, with bounded work and retained variants across restarts. Low nonzero confidence, incomplete or interrupted text, previously entered text, no new speech, and unmatched transcripts require review. Auto-check is still available for matching finalized primary answers without observed uncertainty. Some browsers supply no alternatives or usable confidence, so this cannot eliminate false accepts. A user can confirm an actual incorrect response with Check answer, correct a transcription, cancel or retry; only an explicit check or reliable auto-correct saves progress. Typed grading is unchanged except for negated 2025 branch/legislature answers.

Synthetic events exercise both tests and do not establish acoustic accuracy. Verify on real microphones, accents and browser/device combinations before claiming recognition gains. No new provider, paid API, recordings, model weights or data collection introduced.
