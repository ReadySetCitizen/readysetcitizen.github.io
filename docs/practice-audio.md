# Practice audio — Updates 11.1 and 11.2

Next now reads the new civics question or dictates the next writing sentence once. The visible **Read the next question or sentence automatically** checkbox below Listen is enabled by default; turning it off is saved locally. Listen, Slow playback, selected voice and speed remain available. Initial sessions, reading exercises, grade changes, settings refreshes and session completion do not start narration. An unavailable current answer is not narrated or scored by this feature. A mixed notebook session follows the kind of the new item.

## Preparation and playback

The existing practice player and playback token remain the single playback path. One bundled recording ahead is fetched in the background; at most the current and next prepared bundled clips are retained as object URLs. This is separate from the existing bounded local neural preparation cache. Old bundled URLs are revoked as the deck or voice changes. It never preloads the entire library or an answer recording. Preparing the next clip still benefits manual Listen when automatic narration is disabled.

Ordinary Windows-launcher practice uses prepared neural audio when available and otherwise starts the corresponding bundled recording immediately, preserving the selected voice ID. It no longer waits for an unprepared neural network response. If both the selected and original bundled recordings are missing, the existing neural request remains a last resort. Test voice remains the explicit service-test path. Browser voice startup still depends on the operating system; the existing fallback is retained. Cold network downloads and slow physical devices can still delay playback.

Navigation, Stop, grading, voice changes, session completion and microphone capture cancel pending preparation. Manual Listen can retain the current preparation work. Token and preparation-generation guards reject stale work, including a response arriving after cancellation. Microphone recording and microphone testing stop playback; Listen/Slow and programmatic playback are blocked during either. The library also declines playback during a mic test. Automatic narration never starts a microphone or grades an answer. If a browser denies autoplay, a visible message directs the learner to the native player’s Play button.

The new preference uses `citizenship-next-narration-v1`. Existing progress, backups, voice preferences and Auto-check preferences keep their formats and keys. No new provider, paid service, model download, learner recording or analytics is introduced. Background preparation downloads only public audio already served by the site or launcher.

## Validation and limits

Run the normal build and local test server, then:

```sh
python3 tests/playback.py
python3 tests/audio_followups.py
python3 tests/audio_latency.py --check-prepared
python3 tests/speech_review.py
```

The lifecycle suite checks both exam banks, regular/missed/custom/mock modes, mixed notebook order, keyboard Next, duplicate clicks, reading/completion exclusions, unavailable answers, replay/speed, opt-out/reload, autoplay rejection, prepared-cache bounds/voice changes, very late preparation, a stalled simulated local neural service and microphone exclusion. It checks both themes at 320, 390, 768 and 1200 px. Actual bundled decoding and playback are tested separately from mocked recognition and device speech callbacks. Broader site, notebook, grading and speech regression suites also apply.

`audio_latency.py` measures Next → Listen → the HTML media `playing` event on bundled writing clip w2. It records load/data/canplay events, chosen source, ready/network state and selected voice. Each condition has five new browser contexts; the reported p95 is the largest of those five trials, not a population percentile estimate. A controlled response can delay that clip by 1200 ms, while an identical 1600 ms study dwell allows the next clip to prepare. `--html /path/to/baseline.html` tests an earlier revision; `--dwell-ms 0` tests fast advancement before preparation completes. `--output /path/result.json` saves measurements outside the repository. The CI preparation check requires p95 below 500 ms for the prepared controlled case; it does not impose that bound on cold downloads.

These timings do not measure first physical audible output, network population performance, Windows neural service operation or Safari/Edge/mobile/device speech. Browser autoplay policy can require another tap. The owner’s full 1–5-second device report has not been reproduced on that original hardware. Real-device listening and cold/warm hosted/launcher measurements remain acceptance work; do not promise all playback starts within a fixed duration.

## Measured controlled startup — 2026-12-18

Chromium 156.0.8078.79, Linux x86-64, 3 vCPU AMD EPYC 9V74, 9968 MiB RAM, headless. Automatic narration is disabled in this measurement to isolate preparation for manual replay. Baseline: `0401d11cea4220a0c3585144bee337872a61bfb9`. See [raw timing events and hashes](audio-latency-results.json).

| Case | Dwell before Next | No added delay: median / p95 | 1200 ms clip response: median / p95 |
|---|---:|---:|---:|
| Before | 1600 ms | 28.4 / 95.0 ms | 1237.3 / 1269.4 ms |
| After, prepared | 1600 ms | 33.7 / 47.0 ms | 30.5 / 35.1 ms |
| After, fast advancement | 0 ms | 50.5 / 113.7 ms | 1241.0 / 1279.8 ms |

All five delayed-but-prepared trials used a prepared blob source. With no intentional dwell, the delayed clip still needed a network load; this control demonstrates the remaining cold-path limitation. The change shifts bounded download work earlier and avoids waiting on unprepared local neural synthesis when recordings are available; it does not make a cold network request instantaneous.
