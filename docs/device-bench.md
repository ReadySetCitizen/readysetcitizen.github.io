# Step 15.6 — Local speech device benchmark

The standalone test loads Moonshine Base and Whisper Tiny.en in separate workers on the same origin. It keeps Moonshine resident during the Whisper test, terminates both and repeats with cached model assets. Each pass fetches the manifests. Only bundled Jenny clips are used. No microphone, learner data, grades or reserved validation recordings are involved.

## Reproduce on a device

Use a disposable checkout and a fresh browser profile. The optional preparation downloads pinned model assets. The test itself runs from localhost. From the repository root with Python 3.12, run the following in a Linux shell.

```sh
python -m pip install playwright pyarrow
mkdir -p _site
cp -r local-speech _site/
python tools/prepare_whisper.py
PYTHONPATH=tools python - <<'PY'
from pathlib import Path
from compare_speech import MOON, TINY, prepare
for model in [MOON, TINY]:
    root = Path('device-models') / model
    root.mkdir(parents=True)
    prepare(model, root)
PY
python tools/device_bench.py device-models device-test
python -m http.server 8156 --bind 127.0.0.1 --directory device-test
```

Open http://127.0.0.1:8156/ and select Run test. Repeat with WebGPU unchecked in a separate fresh profile. On phones use a trusted secure origin or localhost. Do not commit generated directories. Clear site data after testing. For the simulated adapter and failure tests, install Playwright Chromium and run `python tests/device_bench.py`.

Record browser version, device model and power mode alongside the JSON. The first sample is a separate first inference. The next six are two passes over a1, a21 and a70. Compare the median of those six. Check every sample's device field as well as the ready field because inference can revert to CPU. Software adapters do not establish hardware acceleration. An unavailable adapter bypasses GPU initialization. If GPU initialization fails, the page retries once in a fresh CPU worker. No Practice settings are changed.

## Cloud measurements

[Raw runs](device-results.json) used Chromium 156 headless on Linux with a two-CPU quota, 8 GiB memory limit and no GPU adapter. A direct GPU request to the existing worker failed with “Failed to get GPU adapter” despite its internal retry. The benchmark checks adapter availability first. Both the WebGPU-preferred run and explicit CPU run therefore used WASM throughout. All 56 outputs were nonempty. Moonshine flagged eight for review. This is a performance test, with no correctness or accuracy inference.

| Mode | Engine | Fresh load | Cached load | Warm median after fresh load | Warm median after cached load |
|---|---|---:|---:|---:|---:|
| GPU preferred, CPU used | Moonshine | 12.68 s | 11.89 s | 537 ms | 655 ms |
| GPU preferred, CPU used | Whisper Tiny | 5.39 s | 3.13 s | 2,329 ms | 2,526 ms |
| Explicit CPU | Moonshine | 11.38 s | 7.58 s | 427 ms | 667 ms |
| Explicit CPU | Whisper Tiny | 3.72 s | 2.96 s | 2,241 ms | 2,187 ms |

Peak summed Chromium process RSS reached 1.74 and 1.80 GB in the paired fresh runs. The raw peakRSS keys 1–4 correspond to each worker stage in order, with 0 before initialization. A Python observer sampled descendant Chromium RSS in decimal MB approximately every 250 ms. Shared pages can be counted more than once. These are whole-browser estimates, not incremental model memory. Startup includes local HTTP, integrity checks and initialization. It excludes internet download time. Two runs and three synthetic clips cannot predict hardware speedups, mobile memory limits or battery cost.

Keep the second model optional. A first fallback in the explicit CPU run would add roughly six seconds for Whisper load and first inference alone. Verify adapter availability, actual inference backend, cache reuse and memory on physical devices before recommending acceleration. The fresh-worker retry is tested with simulated failures only.
