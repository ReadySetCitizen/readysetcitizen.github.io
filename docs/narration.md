# Recorded study voices

The public app and Windows launcher play pre-rendered MP3s from 509 public prompts in prompts.json. No learner answers, microphone recordings or personal data are synthesis inputs. Playback needs no voice model installation or paid API. Device speech can use an online service for changing answers or when selected separately. Moonshine recognizes speech and is independent of this change.

| Previous saved preference | Current recording | Kokoro voice ID |
| --- | --- | --- |
| Automatic or Jenny | Heart | af_heart |
| Guy | Michael | am_michael |
| Aria | Bella | af_bella |

The mapping preserves the selected slot. These are different voices. Old shared links map to the corresponding new choice. Davis remains available only when provided by the device. Existing Original and RMS fallback packs are separate from these three. No old online voice installer or remote synthesis endpoint is needed. Previous releases and browser caches can still contain older files. Use a fresh extracted folder for local upgrades and keep the same study URL for saved progress.

## Sources and regeneration

- [Kokoro-82M model card](https://huggingface.co/hexgrad/Kokoro-82M) and [voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md), published under [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0).
- [Kokoro ONNX model files v1.0](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). The generator verifies SHA-256 against the int8 graph and voice archive before loading. These generation dependencies are not shipped to learners.
- In a separate Python 3.11 environment install kokoro-onnx==0.4.9 and lameenc==1.9.0. From the repository root run python tools/render_voices.py once per pack with heart, michael or bella as the argument. Output is mono MP3, 64 kbps, en-us, speed 0.94. Only run against reviewed public study text.
- Run python tests/recordings.py and browser playback and library checks. Listen for proper names, numbers, dates and multi-answer pauses. Keep the speech research reports tied to their original inputs. New benchmarks use different recordings and cannot be compared as identical trials.
