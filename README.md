# ReadySetCitizen

Free U.S. citizenship practice with spoken prompts, civics questions, English reading and writing, and a personal mistake notebook. No account required. This independent study tool provides practice feedback and has no government affiliation.

**[Open the app](https://readysetcitizen.github.io/)** · [Try a sample question](https://readysetcitizen.github.io/guides/) · [Compare voices](https://readysetcitizen.github.io/voices/) · [Deployment history](https://github.com/ReadySetCitizen/readysetcitizen.github.io/actions/workflows/pages.yml)

## Try it in a minute

1. Open the [study guides](https://readysetcitizen.github.io/guides/) and select **Show answer** under the question about Congress. This works without setup.
2. Open the app, choose the 2008 or 2025 test, and confirm your location. ZIP lookup suggests districts. You can also select one manually.
3. Start a civics session in **Practice**. Try a question, check the feedback and revisit missed questions in **Mistake notebook**.

## How it works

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

Use a checkout with Python Playwright and Chromium installed. Run the first group from the repository root with no live directory dependency.

```sh
python3 tests/grading_coverage.py
python3 tests/civics_evaluation.py
python3 tests/recordings.py
```

The [grading audit](tests/grading_coverage.py) exercises both question banks with synthetic location data. At [revision 1e1f5de](https://github.com/ReadySetCitizen/readysetcitizen.github.io/commit/1e1f5de080367be8b2ec7c58bc0281904c4cb5d3), a separate Node.js replay of its grading cases passed 4,408 expected accepts and 800 expected rejects. These cases test matching rules. They do not measure microphone accuracy or certify current answers.

On Linux with Chromium at `/usr/bin/chromium` and the local server running on port 3000, check the built site, simulated directory updates and playback.

```sh
python3 tests/site.py
python3 tests/officials.py
python3 tests/playback.py
```

See [speech and grading](docs/speech.md), [architecture](docs/architecture.md), [performance](docs/performance-audit.md), [changes](CHANGELOG.md) and [maintenance plans](ROADMAP.md).

<details>
<summary>Branding and compatibility</summary>

Use ReadySetCitizen with the exact inline SVG in the header and welcome dialog. Keep the 300 × 65 viewBox, Inter 750 at 29 with −1.1 tracking, navy #18365D, red #C33D48, white #FFFFFF and soft gray #F4F6FA. Keep status colors independent. Keep the logo and header transparent. In dark mode use #D7E6FF for Ready and Citizen, #FF6B6B for Set and the star, and #8FB4FF for the lines. Use #0F172A for the page, #1E293B for cards and #334155 for borders. Preserve existing browser storage keys on every release.

Your journey to U.S. citizenship starts here.

Learn. Practice. Prepare with confidence.

</details>
