# Required setup handoff

The owner requests a mandatory first-run sequence: Home → Start practicing → choose the 2008 or 2025 civics exam from the two cards → Settings → enter ZIP/state and confirm district → Save and start practicing. The ZIP field is still missing on the deployed static edition. Feedback delivery still does not work.

## Work prepared here
The branch adds clickable exam cards, accessible focus on the exam chooser from Start practicing, an explicit exam selection (including 2008), and a transition to Settings. This is a partial UI draft, not the complete onboarding gate. It is not deployed or browser-tested.

## Remaining integration
- Start with ZIP lookup branch chatgpt/zip-lookup-prep and docs/zip-lookup-handoff.md. Reconcile current main changes; avoid reverting the new voice work. Implement actual static lookup, not just showing the old input.
- Integrate this branch's UI changes. Make the initial step explicit; the existing default 2008 and CA-39 must not count as a user-confirmed selection. Remove hardcoded ZIP 92508 and defaults for new users. Preserve legacy progress and allow legacy users to confirm their real location.
- Add a locally saved setup completion record bound to exam, ZIP, state and confirmed district. Keep ZIP as a string. Use a valid five-digit ZIP and confirmed state/district even if lookup fails and manual selection is used. Invalidate completion when these fields change. Storage failure must be explained; allow the current session to continue after valid manual confirmation without pretending persistence worked.
- Guard all study destinations and quick-start actions until setup is complete, including direct hash URLs, browser history, keyboard actions, library, notebook, progress, and both mock test types. Home, Settings, About/privacy and feedback remain usable. Do not gate search crawler access to public informational copy. Future study pages should keep public guidance accessible without profile setup.
- Do not start a study session or show a question before confirmation. After Save and start practicing, navigate to practice. Returning confirmed users should bypass onboarding when starting practice. Keep both cards available on Home for changing exam.
- Check asynchronous ZIP lookup/officials responses cannot overwrite a changed or confirmed location. Do not require a name when a seat is vacant or the directory fails. No third-party submission of ZIP without owner approval.
- Run current regression suite and add onboarding cases: fresh storage, choosing each card, direct URLs and shortcut bypass attempts, missing/invalid ZIP, leading zeros, split districts, manual fallback, back/refresh, returning users, legacy progress, dark/light themes, mobile keyboard, and Windows launcher.
- Do not merge or deploy the mandatory gate before the ZIP/manual fallback works.

Feedback: review the live button interaction separately from delivery. Existing feedback.js defaults to a local copy draft until an owner-approved Formspree form ID is configured. Do not describe draft copying as successful delivery.

Keep this batch limited to first-run setup and ZIP. Update ROADMAP and CHANGELOG after tests. Report untested items.
