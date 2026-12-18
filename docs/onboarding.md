# Required setup (3.2)

Home cards explicitly select either exam. Study navigation, quick modes and direct hashes redirect to Home until exam selection, then Settings until Save and start practicing confirms a syntactically valid five-digit ZIP, state and district. The ZIP lookup remains advisory; a user may manually confirm location when the dataset fails or does not cover their ZIP. No address or account collected. Existing profile and progress keys remain unchanged; a separate setup record binds exam, ZIP, state and district. Legacy profiles require confirmation even if prefilled. New profiles have blank state/district. Editing location or changing exam invalidates confirmation. Setup can continue for this session if persistence fails. Existing location is retained when ZIP lookup fails. No requirement for a representative's name if vacant/unavailable.

Run tests/onboarding.py and tests/zip_lookup.py with Playwright Chromium. Verify live on mobile and Windows before marking complete. DC/territory support is outside the existing 50-state scope. Census rollover remains tracked separately.

Home is intentionally limited to the search-friendly title, one short description, Start practicing and the two exam cards. Study library, mock tests and other tools remain available through navigation/practice after setup. Hide duplicate sidebar shortcuts and header exam selector on Home only; keep About resources and independent-site disclosure.

### Setup UI refinement

First-time users see only step 1 and the test choices, not a redundant Start practicing link. Step 2 shows ZIP lookup, candidate selection, state/district confirmation, and the primary save button. The current-officeholder table and refresh/source tools remain in Settings after setup. Returning users see their selected exam and location with Continue practicing and a separate Change test action. Both steps use accessible labels and the existing theme variables.


## Update 3.3 — interactive first-time setup guide

Owner request: make the existing required setup feel like a game tutorial that shows exactly where to click next. If the user tries to go elsewhere before setup is complete, bring attention back to the next required control with a gentle pulse.

Implemented visual guidance (not a replacement onboarding flow):
- When no exam is selected, highlight both exam cards equally, with a brief instruction to choose the exam based on the filing date. Never recommend an exam by default.
- After selecting an exam, point to the ZIP field. Once a valid five-digit ZIP is entered, highlight the existing lookup button. When candidates appear, highlight the candidate choices and ask the user to confirm the correct district.
- If lookup is unavailable or the user chooses manual setup, guide them through state and district fields instead. Do not force a network lookup or guess a district.
- Once the location is confirmed, highlight Save and start practicing. Remove all tutorial effects when setupReady() is true. Returning configured learners should not see the first-run guide.
- An unrelated click or blocked study navigation can retrigger a short outline/glow on the current required target and a concise instruction. Do not hijack focus on every click, block About/help/feedback/theme controls, or introduce a full-screen modal. Do not flash or strobe. Respect prefers-reduced-motion with a static outline and accessible text; keep keyboard navigation and screen reader instructions. Avoid infinite animation.
- Allow dismissing visual coaching and reopening it without skipping mandatory validation. Derive steps from current setup state so reload, back navigation, invalid input, manual selection and location edits remain consistent. Preserve existing progress, local-only preferences and session-only fallback if storage fails.

Acceptance: both exam choices, single/multiple ZIP candidates, no match and manual fallback, invalid ZIP, attempted navigation, returning users, keyboard/focus, reduced motion, light/dark themes and 320/390/768/1200 px layouts. Run onboarding/ZIP and full regression tests. Use native CSS/JS and existing theme tokens, no paid dependencies. Keep scope limited to setup. ChatGPT can handle a small visual-only change; reserve a substantial state/routing refactor or independent compatibility review for Codex. Merged in PR #23 after Actions run 50194891934 passed fixtures, regression/build and Census source jobs. Live deployment and physical device acceptance remain to be verified separately.

### Update 3.4 — Enter to Find district
The owner reports that pressing Enter after typing ZIP still requires manually clicking Find district. The earlier handler called lookupZip directly without preventing default, checking key repeat/composition, or honoring the disabled lookup button. A synthetic handler check reproduced duplicate calls (three old calls for initial/repeated/composing Enter, versus one after the change). The original real-device failure has not been reproduced. The ZIP row is now a native form: click and Enter share the submit handler; repeated/composing Enter and submissions during an outstanding lookup are ignored. ZIP lookups abort on edits and time out after 12 seconds with manual fallback. Enter must perform the same validated lookup as a button click exactly once, with normal candidate confirmation and manual fallback. See [Practice and setup follow-ups](practice-followups.md#34--zip-lookup-with-enter).
