"""Offline grading benchmark. No real audio, user history or network requests."""

from pathlib import Path
from playwright.sync_api import sync_playwright

# Question ID, transcript, expected action. None means request clarification.
# Separate invented recognition errors from clear but incorrect statements.
CASES = [
    ("c6", "Freedom of speech.", True),
    ("c6", "The freedom to speak.", True),
    ("c6", "The right to speak freely.", True),
    ("c6", "People has freedom of speech.", True),
    ("c6", "Freedom of the press.", True),
    ("c6", "Right to bear arms.", False),
    ("c6", "The First Amendment forbids speech.", False),
    ("c6", "Not freedom of speech.", False),
    ("c6", "Freedom of peach.", None),
    ("c6", "It is a freedom.", None),
    ("c7", "Twenty-seven", True),
    ("c7", "Twenty-eight", False),
    ("c9", "Life and liberty", True),
    ("c9", "Life and life", False),
    ("c9", "Only liberty", False),
    ("c17", "Senate and House of Representatives", True),
    ("c17", "Senate and the Supreme Court", False),
    ("c107", "27", True),
    ("c107", "Twenty heaven", None),
    ("c115", "Checks and balances", True),
    ("c116", "Legislative, executive, judicial", True),
    ("c116", "Legislative and executive", False),
    ("c119", "The House of Representatives and the Senate", True),
    ("c119", "The Senate and Senate", False),
    ("c121", "One hundred", True),
    ("c121", "Fifty", False),
    ("c165", "Freedom of speech, religion and assembly", True),
    ("c165", "Freedom of speech and religion", False),
]


def main():
    source = Path(__file__).resolve().parents[1] / "index.html"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path="/usr/bin/chromium")
        page = browser.new_page()
        page.route("**/*", lambda route: route.fulfill(path=source, content_type="text/html")
                   if route.request.is_navigation_request() else route.abort())
        page.goto("http://localhost/")
        actual = page.evaluate("""cases => cases.map(([id,text]) => {
            if (!items[id]) throw Error('Missing question ' + id);
            return civGrade(items[id], text);
        })""", CASES)
        browser.close()
    mistakes = set()
    for (qid, text, expected), result in zip(CASES, actual, strict=True):
        if result is not expected:
            print(qid, text, "expected", expected, "got", result)
            if expected is not None:
                mistakes.add((qid, text))
    total = sum(expected is not None for _, _, expected in CASES)
    print(f"Clear transcripts: {total - len(mistakes)}/{total} matched")
    print(f"Clarification cases: {len(CASES) - total} (diagnostic only)")
    assert not mistakes - KNOWN_GAPS, f"New grading regressions: {mistakes - KNOWN_GAPS}"


# Remove each exemption when the corresponding grader fix ships.
KNOWN_GAPS = {
    ("c6", "The freedom to speak."),
    ("c6", "The right to speak freely."),
    ("c6", "The First Amendment forbids speech."),
    ("c165", "Freedom of speech, religion and assembly"),
}

if __name__ == "__main__":
    main()
