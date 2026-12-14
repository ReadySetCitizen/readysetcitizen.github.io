# ReadySetCitizen 9.4

**[Open ReadySetCitizen and start practicing](https://readysetcitizen.github.io/)**

Choose your exam year, then select your state and congressional district in Settings. No download or account required.

Independent U.S. citizenship practice for the 2008 and 2025 civics tests, reading and writing.

## Run the web edition locally

Run `python3 build.py` with network access, then `python3 -m http.server 3000 --directory _site`. Open http://localhost:3000. The build includes study audio and state directories. Browser voices handle changing answers. Use the House.gov link to find your district.

To publish, choose **GitHub Actions** under **Settings → Pages** and run **Publish ReadySetCitizen**. Pushes to main and a six-hour schedule repeat the build. Check the Actions log for directory failures. Every site load checks the published data for the selected state. Snapshots over a day old are rejected. Failed sources leave previous answers in place. Check dates in Settings and verify unconfirmed answers with official sources.

## Windows edition

Run Start_Practice.cmd with Python 3 installed. See README.txt for local speech and exam details. This edition queries directories directly on startup and supports ZIP lookup.

## Moving progress

Export your progress before switching URLs, then import it at the new address. Browser storage is separate for each origin. Keep personal backups out of the repository.

## Browser regression checks

With the static server running on port 3000 and Python Playwright and Chromium installed, run `python3 tests/review.py` and `python3 tests/officials.py`. The review check expects a successful California Senate fetch. The officials test uses simulated data.

## Permanent branding

Use ReadySetCitizen with the exact inline SVG in the header and welcome dialog. Keep the 300 × 65 viewBox, Inter 750 at 29 with −1.1 tracking, navy #18365D, red #C33D48, white #FFFFFF and soft gray #F4F6FA. Keep status colors independent. Keep the logo and header transparent. In dark mode use #D7E6FF for Ready and Citizen, #FF6B6B for Set and the star, and #8FB4FF for the lines. Use #0F172A for the page, #1E293B for cards and #334155 for borders. Preserve existing browser storage keys on every release.

Your journey to U.S. citizenship starts here.

Learn. Practice. Prepare with confidence.

## Public study guides

The [study guides](https://readysetcitizen.github.io/guides/) provide standalone, crawlable reference pages for both exams, English reading/writing, interview practice, FAQ and privacy. They do not require setup to read; links into practice still respect the normal setup gate. The guide pages use device light/dark preference. See [search audit](docs/search.md).

## Project layout

Start with [AGENTS.md](AGENTS.md) and [ROADMAP.md](ROADMAP.md). See [changes](CHANGELOG.md) and the [architecture audit](docs/architecture.md). The app lives in index.html with recordings in audio/. build.py and civics_live.py generate _site/ for .github/workflows/pages.yml. launch.py supports the Windows edition. Keep generated files and personal backups outside commits.

## Release checks and feedback

Run `python3 tests/site.py` against the local build. Set TEST_URL to another server root including the trailing slash when needed. Run `python3 tests/feedback.py` and `python3 tests/speech_baseline.py` for isolated feedback and grading checks. See [search audit](docs/search.md), [speech benchmark](docs/speech.md) and [release checks](.agents/skills/verify-pages/SKILL.md).

Feedback currently copies a local draft. It does not send reports. See [private delivery setup](docs/feedback.md) before enabling a provider.

## Playback voices

[Practice with Jenny](https://readysetcitizen.github.io/?voice=jenny#practicePanel) or choose **Practice → Voice settings → Natural voices**. Automatic (recommended) uses Microsoft Jenny. Select Jenny, Guy or Aria and press **Test voice**. The direct link temporarily chooses Jenny without overwriting a previously saved narrator. Selecting a voice in the menu saves it.

The web edition serves static MP3s generated from the 509 public prompts using the same Microsoft US English neural IDs as the original launcher (edge-tts 7.4.2, default pitch and rate). The site loads individual recordings on demand. No microphone or learner data was used to create them. The local Windows launcher can also synthesize live speech. Davis is available only if the browser provides that Microsoft voice. Changing answers without a matching clip use an available browser voice. Browser voices may use network speech services. Original and RMS remain selectable standard recordings. RMS uses CMU Flite via FFmpeg.

Run `python3 tests/recordings.py` to check the neural packs. Run `python3 tests/playback.py` against the static build for recording playback, simulated browser selections and saved voice checks.

[Compare practice voices](https://readysetcitizen.github.io/voices/). The four Kokoro previews use the existing preview text in prompts.json with Kokoro ONNX v1.0 int8 at 0.94 speed, en-us, af_heart, af_bella, am_michael and am_adam. See the [Apache-2.0 model card](https://huggingface.co/hexgrad/Kokoro-82M) and [ONNX release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). The site serves static recordings without a synthesis API or model downloads.

## Interview practice

After confirming your exam and location, open **Interview**. Choose a fictional applicant and a short or full session. Use the profile card for facts and **Hint** for help. Listen, rephrase, type or use the optional microphone. Review the text before confirming. Edit or retry before choosing Next.

Only use fictional information. Browser speech recognition may send audio to a remote service. Typed responses need no speech service. Leaving the interview clears the session. No interview answers are added to saved progress or backups. This is independent practice with illustrative wording and cannot predict an immigration decision.

See [interview notes and checks](docs/interview-bank.md#update-7-draft) for scope and limitations. Guided is the default. The [Update 8 draft](docs/conversation.md) adds Realistic, Challenging, N-400 practice and English conversation. Check **Read each question aloud** for narration. Try “Please repeat” or “Slower” during dialogue. In Realistic and Challenging, edit before confirming because most answers advance immediately.
