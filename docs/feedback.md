# Private feedback

Current implementation: feedback.js copies a local draft with its endpoint disabled. No actual delivery has been verified.

## Owner cost requirement

No paid plan, usage-based charge, paid overage or temporary free trial. Do not select a feedback provider that requires payment to continue as usage increases. Formspree and similar capped freemium submission services are rejected for this project.

## Selected provider: Google Forms (owner approved; not enabled)

Google Forms personal/free account supports a published responder form, embedding, private responses, CSV exports, Google Sheets linking and built-in email notifications.

Official documentation checked 2026-12-12:
- https://support.google.com/docs/answer/2839588
- https://support.google.com/docs/answer/139706
- https://www.googleapps.com/forms/about/

Google documents a 500,000 response and 1 GB per-form limit from September 2026. Export and delete existing responses to continue accepting new ones without buying a plan. Some dashboard functions and Sheets sync stop at lower thresholds; plan periodic exports. Google account storage and service/abuse policies still apply. This is a no-required-paid-upgrade option, not an unlimited-capacity guarantee.

## Implementation plan (owner approved)

1. Owner creates a free Google Form named ReadySetCitizen Feedback, with feedback category, description, optional contact email. No file upload, required login, automatic email collection or one-response-per-user restriction. Disable public results summaries. Publish with anyone-with-link responder access.
2. Enable built-in notifications for new responses; keep form responses and linked sheet private. Share only published responder URL, not editing access.
3. Replace the inactive delivery flow with a supported Google Forms embed or clearly labeled link inside the existing feedback interface. Lazy-load only on user action; disclose Google processing. Avoid undocumented cross-origin submission endpoints, paid add-ons and custom Apps Script unless separately reviewed.
4. Test with anonymous private-browser submission and verify receipt in the owner dashboard/email. Ensure mobile, keyboard, dark/light theme, failure and fallback paths work.
5. If limits are approached, export/archive responses securely and delete archived entries from the form; do not purchase storage or upgrades. Do not collect sensitive applicant information.

Alternative no-per-submission-charge fallback: user-initiated email through a dedicated project address, but this exposes a public contact address, requires an email client and is subject to mailbox/provider limits. GitHub Issues is public and requires login, so is unsuitable for private anonymous feedback.

Owner approved Google Forms. No provider has been activated yet; published responder URL, website integration and end-to-end testing remain pending.
