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
    ("c96", "40 Freddy original colonies", False),
    ("c221", "40 Freddy original colonies", False),
    ("c96", "There were 13 original colonies", True),
    ("c221", "There were thirteen original colonies", True),
    ("c82", "Broadway to", False),
    ("c82", "World War II", True),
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
    ("c116", "Legislative, executive, not judicial", False),
    ("c116", "Legislative and executive, judicial is forbidden", False),
    ("c119", "The House of Representatives and the Senate", True),
    ("c119", "The Senate and Senate", False),
    ("c119", "Senate and not the House of Representatives", False),
    ("c119", "Senate and House of Representatives", True),
    ("c121", "One hundred", True),
    ("c121", "Fifty", False),
    ("c165", "Freedom of speech, religion and assembly", True),
    ("c165", "Freedom of speech and religion", False),
    ("c165", "Freedom of speech, religion and speech", False),
    ("c165", "Freedom of speech, religion and assembly is illegal", False),
]


def main():
    source = Path(__file__).resolve().parents[1] / "index.html"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path="/usr/bin/chromium")
        page = browser.new_page()
        page.route("**/*", lambda route: route.fulfill(path=source, content_type="text/html")
                   if route.request.is_navigation_request() else route.abort())
        page.goto("http://localhost/")
        page.evaluate("""()=>{changeVersion(2008);$('profileZip').value='92508';selectState('CA',false);selectDistrict('39');saveSetup()}""")
        actual = page.evaluate("""cases => cases.map(([id,text]) => {
            if (!items[id]) throw Error('Missing question ' + id);
            return civGrade(items[id], text);
        })""", CASES)
        page.evaluate("""()=>{
            voiceSession={question:deck[i].id,previous:'',committed:'',final:'uncertain text',
                          interim:''};
            settleVoice(voiceSession,true);
            if(checked || voiceSession || records[deck[i].id]?.attempts ||
               $('voiceCorrections') || $('heardChoices')) throw Error('Unexpected grading');
        }""")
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
    assert not mistakes, mistakes

if __name__ == "__main__":
    main()
