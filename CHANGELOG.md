# ReadySetCitizen changes

## Project documentation

Added the live demo, grading evidence and maintainer link to the README. Consolidated development notes and removed obsolete review instructions. Earlier working notes remain in [Git history](https://github.com/ReadySetCitizen/readysetcitizen.github.io/tree/0f38d94d6d43a673b3ab91c4337de6e324940e61).

## Recorded voices

Replaced online narration generation with three prerecorded Kokoro voice packs. Existing voice preferences still work. See [recording sources and regeneration](docs/narration.md).

## Grading and district lookup

- Expanded answer matching and checks for both civics banks. See [grading](docs/speech.md) and [validation results](docs/phase-a.md).
- Preserved district map checksums across Windows checkouts. See [portability tests](docs/phase-b.md) and [district data](docs/zip-lookup.md).

## Study experience

Added local progress, backup recovery, spoken practice and review of missed answers. See [architecture](docs/architecture.md) and [performance measurements](docs/performance-audit.md).
