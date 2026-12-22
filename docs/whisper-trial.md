# 14.2 · Local speech experiment

Open [Whisper speech check](https://readysetcitizen.github.io/speech-check.html). Start with CPU. Load Whisper only on a suitable connection. The first load checks 102,098,862 bytes of runtime, configuration and model assets plus small site scripts. Allow memory beyond the download size for decoding and inference. The browser may evict cached files. Close the check to stop it. Clear this site's model cache via developer tools (Cache Storage, rsc-whisper-base-en-v1). Clearing all site data would also erase study progress.

## Decision record

The [CPU screen](local-speech-benchmark.md) used 42 synthetic clips per condition in a different runtime. These measurements are for candidate selection only.

| Candidate | Evidence | Decision |
|---|---|---|
| Browser Web Speech | No model shipped by the site. Browser processing and service availability vary. | Existing Practice default and separate comparison link |
| Whisper tiny.en | 74.5 MiB, 359.2 MiB process peak, 0.447 s clean warm median, 29/42 exact in noise | Smaller option if resource use is prohibitive |
| Whisper base.en | 140.9 MiB, 418 MiB process peak, 0.751 s clean warm median, 36/42 exact in noise | Test quantized English Base in a browser first |
| Whisper small.en | 244M parameters versus 74M for Base. No measured browser budget here. | Defer until Base is tested on real devices |
| Moonshine Tiny English | MIT model card. Different runtime path, no matched measurements yet. | Consider if Base misses latency or accuracy goals |

Sources: [Whisper model table and MIT license](https://github.com/openai/whisper), [Moonshine](https://huggingface.co/UsefulSensors/moonshine-tiny), [ONNX conversion](https://huggingface.co/onnx-community/whisper-base.en/tree/51eefc0af78b103839eda9e7e4f4186acc6517fe), [Transformers.js WebGPU](https://huggingface.co/docs/transformers.js/guides/webgpu). See local-speech/NOTICES.txt. The conversion's metadata lacks a separate license declaration. The upstream Whisper weights are MIT licensed.

## 14.3 Integration decision

Keep Practice on browser speech. Initial single-speaker runs matched 5/12 in the browser and 9/12 using local CPU with a 2.18 second median. Local missed one civics phrase and two names. Neither control passed incorrectly. These runs cannot establish population accuracy. The comparison is standalone and excluded from indexing. Use [browser mode](https://readysetcitizen.github.io/speech-check.html?engine=browser) for the control. Build the page with python3 tools/speech_page.py after creating _site.

The new candidate filters low rumble and trims long quiet margins with context. Spelling hints use a small fixed list of public example names only in name trials. They never change raw matches or grades. Compare with fresh runs, including held-out names. Measure a 95% target on a larger set, since 11/12 is only 91.7%.

## Matched comparison

Use the [browser protocol](speech.md) and identical microphone, room, distance and device. Alternate engine order across volunteers. Read all 12 phrases once per run, including both controls. Do not give the model a vocabulary list, prompt or expected answers. Count errors. Log browser, device class, backend, room, four totals and median processing seconds manually. Keep cold load separate. Do not collect recordings or identity.

Target at least 11/12 matches, zero missing, zero rejected correct answers and zero accepted controls in a complete run, plus median processing below two seconds. Latency runs from submission to worker result for counted nonempty transcripts. No automatic promotion. Repeat across speakers and devices including Opera GX, Chrome, Edge, Safari, Firefox and mobile. Missing measurements remain unknown. Check wrong answers independently with larger controls before integration.

## Data flow and threat model

- Normal study never imports this client. Consent loads static assets from Pages. No key, inference server or account. GitHub Pages bandwidth and cache quotas apply. Upstream package or model outages may prevent fresh builds. The optional bundle can be omitted without blocking study.
- Build verification checks exact sizes and SHA-256 before publication. Browser verification includes cached content before import. Untrusted model paths are blocked. A compromised origin could replace the manifest and scripts together. Protect repository write access and review any hash change against upstream independently.
- The test starts with the saved mic and raw input. Select another input or uncheck raw to request browser processing. These overrides last only for the test. The worklet captures at the browser context rate and selects the strongest channel per block. After capture, resample to 16 kHz and apply bounded gain. No frames, silence and inadequate signal prompt a retry before grading. Report capture failures separately since these retries are excluded from the denominator. Manual stop or the 15-second limit releases tracks before inference. A worker receives only audio, ignores short or near-silent input and uses one WASM thread by default. WebGPU must transcribe the bundled Jenny preview before microphone access. A mismatched sample restarts the worker in CPU mode. Runaway text on user audio triggers a CPU retry and is discarded if still implausible. Short clips get silence padding and bounded gain. Browser drafts remain ungraded. Sustained noise can still produce words. No silent switch to browser recognition.
- No transcript history, audio cache, analytics or score writes in the check. Closing terminates the worker. Existing site directory lookups are independent of speech. A cached model alone does not guarantee offline page startup.
- CI assembles the static files with python3 tools/prepare_whisper.py after copying local-speech and index.html into _site. Run python3 tests/local_speech.py with Playwright Chromium. Test the real model on bundled narration, silence, corrupted cache, offline inference, simulated microphone cleanup and progress isolation. Browser engine navigation checks alone do not verify local inference.

## Independent speaker evaluation

Run Speech evaluation in GitHub Actions to test the deployed worker code on the selected revision. The job also runs on changes to its workflow or evaluation script. Use this on candidate revisions before a release decision. No microphone or app analytics are required.

Data attribution — Mozilla Common Voice English, [Trelis 500-clip scripted test subset](https://huggingface.co/datasets/Trelis/cv-en-scripted-test-500), CC0 1.0. The evaluation pins the revision and SHA-256, reads only the evaluation columns and sends only audio to the recognizer. The dataset never enters the Pages build. No recordings, speaker IDs or transcripts are written to logs or artifacts.

The sampler rotates through nonempty metadata labels with a deterministic clip ordering. It keeps up to 48 distinct speaker IDs and distinct sentences of 2–14 words lasting at most eight seconds. IDs approximate individuals. Labels are dataset descriptions, can overlap and may include multiple accents. The sample is intentionally varied, not population weighted. Small groups cannot support a ranking.

Run the same quantized English Base CPU worker in offline Chromium after model initialization. Decode recordings directly to 16 kHz. Exclude microphone hardware and the browser speech service. Report exact normalized sentence matches, total word edits divided by reference words, empty transcripts including gated clips, and median inference time for ungated clips. Case and punctuation are ignored, apostrophes removed, number words and digits kept distinct. This differs from the civics check. Empty results count as deletions. The CI pass condition detects gross failures only.

Keep this sample fixed for regressions. Do not tune on its transcripts or treat a pass as a 95% claim. For a release decision use an additional untouched sample and separately measure consenting speakers reading short civics answers, unfamiliar names, near misses and wrong-answer controls across devices. Record capture failures and false accepts separately. Include volunteers from varied language backgrounds without asking for immigration history.

## Comparing engines

Run Speech comparison from GitHub Actions and read the multi-speaker job summary. The workflow downloads pinned model files and checks their sizes and SHA-256 hashes. Each model runs in a fresh Chromium session using the same offline CPU worker. No microphone, user recordings or API keys are needed. If hosting capacity is unavailable, defer the comparison. Study remains available.

Rank by word edit errors divided by reference words across 48 public English clips with distinct speaker IDs. Also check whole-clip matches and empty results. The separate study columns count matches across 12 prompts in two synthetic voices, including five names per voice. The study check treats equivalent number formats, World War II variants and spaced JD initials alike. Neither set establishes accuracy across accents or live civics grading.

Three-way consensus picks the nonempty transcript with the lowest total word edit distance to the others. Ties favor Whisper Small English, Whisper Base English, then Moonshine Base. Five-way adds Whisper Tiny English and Moonshine Tiny in that order. The fast pair uses Moonshine Base and Whisper Tiny English when they agree on a nonempty result. Otherwise it includes Whisper Small English and uses the same distance rule in fast-pair-first order. No combination sees the reference.

Times are median seconds after loading. Models share runner resources. Combination times sum the component times per clip and simulate skipping Small on agreement. Measure actual device latency, memory and download costs before rollout.

## Moonshine comparison

[Try Moonshine Base](https://readysetcitizen.github.io/speech-check.html?engine=moonshine) on CPU. Choose Load Moonshine for an optional 89,422,925 bytes including the shared runtime. Start the microphone separately. Switch engines between sessions. Each switch clears the check. The browser may evict cached model assets. To clear only this model, delete rsc-moonshine-v1 from Cache Storage.

Pages assembles the pinned Base export from onnx-community at build time. If its host is unavailable and no verified cache is available, Whisper and typed practice remain independent. The worker verifies every file before inference. No user audio is sent to the model host.

Speech comparison also runs tools/compare_speech.py with MOONSHINE_ONLY=1 to compare Base and Workmind's V2 Small batch export on identical recordings. Only V2 needs padding to 80-sample frames. The [initial screening](https://github.com/ReadySetCitizen/readysetcitizen.github.io/actions/runs/50929336127/job/157217417454) padded both candidates. Base had 28 exact public matches and Small had 24. Both matched all 24 synthetic study clips. Small requires about 192 MB with runtime. The Medium export reviewed uses five separate graphs and needs a different decoder. No Medium accuracy is inferred from these tests.

Do not use these figures to estimate performance by accent. Check unscripted civics speech, live microphone conditions, wrong answers, device memory and latency before considering changes to Practice.

### Independent Moonshine check

Run from the repository root with Python Playwright, Chromium and PyArrow installed. Prepare the shared runtime and pinned model files first.

```sh
mkdir -p _site
cp -r local-speech _site/
python3 tools/prepare_whisper.py
python3 tools/prepare_moonshine.py
python3 tools/evaluate_speech.py --engine moonshine --held-out
```

The default command still runs Whisper on the original sample. The Moonshine option selects the same worker query as Practice, including its short-clip alignment and retry. The held-out option continues the deterministic selection after the original 48, retaining all speaker and normalized sentence exclusions. It scores up to 48 additional recordings. Independence here applies to the original benchmark. Model training overlap is unknown. Treat this batch as a regression set once reviewed.

With the worker at `cf44438` and digest-verified Moonshine Base assets from Pages, Chromium 156 on Linux (CPU WASM) matched 13 of 31 normalized sentences exactly. There were 63 word edits across 283 reference words (22.3% WER), including two empty transcripts. The capture gate rejected zero clips. Median worker time was 0.96 seconds after initialization and decoding. A separate check confirmed no shared IDs or normalized sentences with the original 48. Label counts were 27, 2 and 2. This distribution cannot establish performance across accents. These scripted English recordings do not measure civics grading, live microphone capture or end-to-end response time.

### Moonshine retry

With the same Chromium CPU setup, a single retry after an empty or discarded result recovered one exact sentence. Clips longer than two seconds reuse the filtered clip without the additional silence or gain. Short clips use the padded retry. Every retry is review-only. Run `node tests/moonshine_retry.mjs` to check worker decisions independently of model downloads.

| Sample | Before exact | Retry exact | Word edits before → after | Empty before → after |
|---|---:|---:|---:|---:|
| Original held-out batch | 13/31 | 14/31 | 63 → 55 of 283 | 2 → 1 |
| Additional check | 14/32 | 14/32 | 36 → 36 of 292 | 1 → 1 |

For the additional check, exclude speaker IDs and normalized sentences from both earlier batches. Sort the same corpus by ascending SHA-256 of clip ID. Take the first 32 distinct speakers and sentences satisfying the same length and duration limits with a nonempty speaker ID, allowing missing accent labels. This sample was also used to compare a broader change that removed gain and padding on long speech. That change increased word edits on the additional check from 36 to 38, so it was dropped. These exploratory results do not establish a general accuracy gain. An extra inference adds delay on failed clips. No microphone, GPU or phone measurements are included.
