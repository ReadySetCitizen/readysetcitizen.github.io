# Required setup (3.2)

Home cards explicitly select either exam. Study navigation, quick modes and direct hashes redirect to Home until exam selection, then Settings until Save and start practicing confirms a syntactically valid five-digit ZIP, state and district. The ZIP lookup remains advisory; a user may manually confirm location when the dataset fails or does not cover their ZIP. No address or account collected. Existing profile and progress keys remain unchanged; a separate setup record binds exam, ZIP, state and district. Legacy profiles require confirmation even if prefilled. New profiles have blank state/district. Editing location or changing exam invalidates confirmation. Setup can continue for this session if persistence fails. Existing location is retained when ZIP lookup fails. No requirement for a representative's name if vacant/unavailable.

Run tests/onboarding.py and tests/zip_lookup.py with Playwright Chromium. Verify live on mobile and Windows before marking complete. DC/territory support is outside the existing 50-state scope. Census rollover remains tracked separately.

Home is intentionally limited to the search-friendly title, one short description, Start practicing and the two exam cards. Study library, mock tests and other tools remain available through navigation/practice after setup. Hide duplicate sidebar shortcuts and header exam selector on Home only; keep About resources and independent-site disclosure.

### Setup UI refinement

First-time users see only step 1 and the test choices, not a redundant Start practicing link. Step 2 shows ZIP lookup, candidate selection, state/district confirmation, and the primary save button. The current-officeholder table and refresh/source tools remain in Settings after setup. Returning users see their selected exam and location with Continue practicing and a separate Change test action. Both steps use accessible labels and the existing theme variables.
