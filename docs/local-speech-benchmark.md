# Local speech engine screening

This opt-in research tool compares CPU speech recognition on public, bundled synthetic study recordings. It does not change the website, Windows launcher, default Web Speech recognizer, grading or progress. It never uploads audio and does not download models automatically. Models and result transcripts belong outside Git.

## Corpus and measurements

The fixed corpus contains 21 prompt IDs from `prompts.json`, each in the Jenny and Guy packs: 42 clips. Each clip is decoded to mono signed 16-bit PCM at 16 kHz with FFmpeg and tested clean and with deterministic white noise at 15 dB whole-clip SNR (84 trials per engine). These are existing synthetic study voices, not learners, accent cohorts, microphone captures or held-out human speakers. Text references are the intended generation scripts, not independently human-verified transcriptions. Parenthetical digits in the script can cause a number to be spoken twice. Do not remove those repetitions to improve a score.

The samples deliberately include reported difficult names, government terms and quantities. Selection is a small challenge screen, not a random or representative sample of either exam. No expected-answer prompts, vocabulary grammar, reference transcript or phrase bias is passed to an engine. Parameters and corpus are fixed across engines. All engines run sequentially in separate processes to avoid competing for CPU.

- Strict word error rate (WER): word-level substitutions, deletions and insertions divided by reference words. Lowercase and punctuation normalization only. WER can exceed 100%.
- Equivalent WER: additionally normalize U.S./US, World War II/two, and digit integers below 1000 to words. No phonetic substitutions, deduplication, wrong-number correction or expected-name replacement. Ordinal and other formatting differences can still count as errors. Exact transcripts use this normalization.
- Time: model load includes imports/initialization, followed by first inference and subsequent whole-clip inference median/p95 (nearest rank). Decoding and noise generation are outside inference timing. These are offline batch completion times, not streaming end-of-speech latency. First inference means a new process, not an empty OS disk cache; noise trials follow their clean clip.
- Real-time factor: summed inference seconds divided by summed audio seconds, including the first inference. Below 1 means faster than the audio duration on this CPU.
- Memory: Linux process peak RSS includes Python, libraries, decoded PCM preparation and the model; it excludes the FFmpeg child process. It is not isolated model memory or browser memory. Model bytes are uncompressed directory file sizes, excluding download cache metadata; package/dependency sizes are additional.

Result JSON includes per-clip transcripts, timing, source and PCM SHA-256 hashes, model file hashes, package versions and the source commit. Do not commit any future personal audio or private transcripts. Informed consent and a separate human reference review are required before using learner data.

## Reproduce

Use Python 3.12 on Linux with FFmpeg. Create a separate environment and install `tools/speech-benchmark-requirements.txt` into it. This is not part of the site build or CI dependency path. The small unit suite needs only the Python standard library:

```sh
python3 -m unittest discover -s tests -p test_speech_benchmark.py
```

Download models explicitly to a directory outside the checkout:

- [Whisper tiny.en, CTranslate2 conversion](https://huggingface.co/Systran/faster-whisper-tiny.en/tree/0d3d19a32d3338f10357c0889762bd8d64bbdeba): revision `0d3d19a32d3338f10357c0889762bd8d64bbdeba`.
- [Whisper base.en, CTranslate2 conversion](https://huggingface.co/Systran/faster-whisper-base.en/tree/3d3d5dee26484f91867d81cb899cfcf72b96be6c): revision `3d3d5dee26484f91867d81cb899cfcf72b96be6c`.
- [Vosk small English US 0.15](https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip); unpack the archive locally.

For each Whisper directory, obtain `config.json`, `model.bin`, `tokenizer.json` and `vocabulary.txt` from the pinned revision. Whisper runs on CPU, int8, two threads, one worker, beam 5, English, temperature 0, no VAD, no prior-transcript conditioning. Vosk uses its default unconstrained decoder, a fresh recognizer per clip and 250 ms PCM chunks; chunk feeding is unpaced. Use the same model directories and package versions when comparing runs. Models are free to run locally; Whisper conversions declare MIT and the [Vosk model catalog](https://alphacephei.com/vosk/models) lists the small model as Apache 2.0. Review licenses again before redistributing a future browser package. Public download hosts may rate-limit or become unavailable; retain a local cache and keep typed/browser fallback.

Example, using the Python interpreter in that separate environment:

```sh
python tools/speech_benchmark.py --engine whisper --model /path/to/tiny.en --output /path/outside/repo/tiny-results.json
python tools/speech_benchmark.py --engine whisper --model /path/to/base.en --output /path/outside/repo/base-results.json
python tools/speech_benchmark.py --engine vosk --model /path/to/vosk-model-small-en-us-0.15 --output /path/outside/repo/vosk-results.json
```

No paid API, server hosting, account or recurring operating charge is required. Downloads consume bandwidth and models consume local memory/CPU. The benchmark runs explicitly; study never depends on its packages or model availability.

## Release gate

This CPU screen cannot select a browser engine. It does not compare actual browser Web Speech output, WASM/WebGPU performance, mobile thermals, microphone early cutoffs, retry rates, calibrated confidence or browser download/install behavior. Do not infer accent accuracy or fairness from synthetic voices. Next, test consented, independently transcribed speakers held out from development, report per-speaker/accent/device errors and critical names/numbers, and grade reference and recognizer output separately for false accepts/rejects and clarification rate. Test unsupported devices, offline operation, cancellation and microphone/playback exclusion before any optional runtime integration. Preserve typed input and the existing browser recognizer; no silent remote fallback or answer-dependent recognition.

## Measured CPU screen — 2026-12-18

One sequential run per engine, 84 trials each, on 3 vCPU AMD EPYC 9V74 with 9968 MiB RAM, no GPU, Linux x86-64, Python 3.12.14 and FFmpeg 7.1.5. Audio source commit: `22f2e255c4f42b038031df604c95bca441360577`. Each condition contains 224.808 seconds of audio and 392 equivalent reference words. See [machine-readable measurements](speech-benchmark-results.json) for per-trial errors/timing, hashes, model versions and public failure examples. Raw result files stay outside Git.

| Engine | Clean equivalent WER | Noise equivalent WER | Clean exact / 42 | Noise exact / 42 | Model MiB | Peak process MiB |
|---|---:|---:|---:|---:|---:|---:|
| Whisper tiny.en | 4.59% | 34.44% | 32 | 29 | 74.5 | 359.2 |
| Whisper base.en | 2.55% | 3.83% | 36 | 36 | 140.9 | 418.0 |
| Vosk small US 0.15 | 5.61% | 8.93% | 30 | 23 | 67.6 | 315.5 |

| Engine | Load / first inference (s) | Clean warm median / p95 (s) | Noise warm median / p95 (s) | Clean / noise real-time factor |
|---|---:|---:|---:|---:|
| Whisper tiny.en | 0.910 / 0.496 | 0.447 / 0.814 | 0.462 / 0.739 | 0.095 / 0.100 |
| Whisper base.en | 0.635 / 0.891 | 0.751 / 1.584 | 0.728 / 1.119 | 0.159 / 0.149 |
| Vosk small US 0.15 | 0.316 / 0.507 | 0.623 / 1.618 | 0.604 / 1.693 | 0.153 / 0.153 |

Base.en had the lowest script-relative WER in this screen, but did not win every name: its Jenny output for Mark Takano was “Mark Taccano.” Tiny.en spelled all six clean isolated name clips correctly when spaces/punctuation were removed (including J.D./JD); base.en spelled five and Vosk two. This small, selected set is not a general name-accuracy estimate. Vosk rendered both JD Vance clips as “jd events” and Mark Takano as “mark tech otto” / “mark tackle know.” No such forms are added to accepted answers.

Tiny.en’s noisy Jenny “six (6)” trial generated a long sequence of sixes and sevens (110 equivalent word errors); that one clip dominates its noisy WER. It is retained in the aggregate. Single-run timing and that outlier need repeat testing; no confidence intervals are claimed. Strict clean/noise WER respectively was 9.28%/39.43% for tiny, 6.70%/6.44% for base, and 12.89%/16.24% for Vosk; formatting and scripted repeated numbers explain part of the difference from equivalent WER.

Decision: keep the current website recognizer and conservative transcript review. Carry base.en forward as a candidate for an optional browser feasibility experiment, with tiny.en as a smaller/faster comparator. Neither the converted CTranslate2 model size nor CPU RSS predicts the size/performance of a quantized ONNX/WASM/WebGPU browser package. Vosk remains a small offline comparator, with these name errors recorded. No engine is promoted to production from this synthetic screen.
