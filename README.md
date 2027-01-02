# ReadySetCitizen

Built and maintained by [Aleksandar Videv](https://github.com/AlexanderVidev).

Practice U.S. civics, reading and writing with spoken prompts, immediate feedback and a personal mistake notebook. ReadySetCitizen is free, requires no account and has no government affiliation.

**[Open the app](https://readysetcitizen.github.io/)** · [Try a sample question](https://readysetcitizen.github.io/guides/) · [Compare voices](https://readysetcitizen.github.io/voices/) · [Deployment history](https://github.com/ReadySetCitizen/readysetcitizen.github.io/actions/workflows/pages.yml)

## Try it in a minute

1. Open the [study guides](https://readysetcitizen.github.io/guides/) and select **Show answer** under the question about Congress. This works without setup.
2. Open the app, choose the 2008 or 2025 test, and confirm your location. ZIP lookup suggests districts. You can also select one manually.
3. Start a civics session in **Practice**. Try a question, check the feedback and revisit missed questions in **Mistake notebook**.

For a closer look at how the app evaluates spoken answers, see the [speech and grading guide](docs/speech.md). It explains the difference between recognizing speech and grading the resulting text.

## How it works

The browser handles practice and grading. A scheduled Python build prepares the public data for GitHub Pages, so learners can study without a live grading server.

| Component | Engineering choices |
| --- | --- |
| [Browser app](index.html) | Plain JavaScript evaluates answers across 100 questions for 2008 and 128 for 2025. The grader recognizes alternative wording and counts distinct answers when a question asks for several. Learners can correct a grade. |
| [Location data](zip_districts.py) | Python builds a ZIP-area index from Census data. Manual district selection remains available if lookup fails or a ZIP spans several districts. |
| [Public directories](civics_live.py) | A [Python build](build.py) fetches shared sources concurrently and generates state snapshots. The browser rejects snapshots older than 24 hours. Check dates in Settings and confirm uncertain answers with official sources. |
| [Audio](docs/narration.md) | Three Kokoro voices cover 509 prompts each. Static MP3s let learners hear recorded questions without installing a model. Browser voices for changing answers may use network services. |

Progress stays in browser storage. Export a backup before switching devices or site addresses. Keep personal backups out of Git. On the production site, submitting a bug report uses a verification challenge and a reporting endpoint. Local builds offer a copyable draft. See [feedback details](docs/feedback.md).

## Run locally

From the repository root with Python 3 and network access for the directory build, run

```sh
python3 build.py
python3 -m http.server 3000 --directory _site
```

Open [localhost:3000](http://localhost:3000). The [Pages workflow](.github/workflows/pages.yml) also prepares optional local speech assets. It runs on pushes to main, on a six-hour schedule and on manual dispatch. For the Windows edition, run `Start_Practice.cmd` with Python 3 installed. See [Windows instructions](README.txt).

## Verify the app

Install Python Playwright and Chromium, then run these checks from the repository root. They use local fixtures and recordings.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/grading_coverage.py
python3 tests/civics_evaluation.py
python3 tests/recordings.py
```

The [grading audit](tests/grading_coverage.py) exercises both question banks with synthetic location data. At [revision 1e1f5de](https://github.com/ReadySetCitizen/readysetcitizen.github.io/commit/1e1f5de080367be8b2ec7c58bc0281904c4cb5d3), a separate Node.js replay of its grading cases passed **5,208 checks** (4,408 expected accepts and 800 expected rejects). These cases test matching rules. They do not measure microphone accuracy or certify current answers.

On Linux with Chromium at `/usr/bin/chromium` and the local server running on port 3000, check the built site, simulated directory updates and playback.

```sh
python3 tests/site.py
python3 tests/officials.py
python3 tests/playback.py
```

See [speech and grading](docs/speech.md), [architecture](docs/architecture.md), [performance](docs/performance-audit.md) and [release history](CHANGELOG.md).
