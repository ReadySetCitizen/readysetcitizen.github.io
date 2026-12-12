# Private feedback

The default is a local draft. Nothing goes over the network. Copying puts the draft on the device clipboard. No feedback is persisted by the app. The floating button moves to the footer when it would overlap controls.

## Delivery options

All three work without a Pages backend. Recheck terms before enabling a service.

- [Formspree](https://formspree.io/plans/) supports direct form posts, notifications, dashboard review and spam filtering with minimal maintenance. Its historically advertised 50 submissions/month free allowance and response format need confirmation. The vendor blocked documentation requests in this environment. Quota exhaustion or spam filtering can prevent delivery.
- [Google Forms](https://support.google.com/docs/answer/139706?hl=en) offers a hosted form, a response dashboard and optional email alerts. No simple monthly free cap was confirmed. Turn off sign-in, email collection and public response summaries. An external form requires a second UI and anonymous submissions increase abuse risk. Avoid undocumented submission endpoints.
- [Web3Forms](https://web3forms.com/pricing) advertises 250 submissions/month free, spam protection and hCaptcha. Direct email delivery is convenient but depends on inbox filtering. A public access key and optional CAPTCHA introduce abuse and privacy considerations.

Formspree is the provisional choice for a native dialog and private review. Do not enable it without owner approval for the provider and privacy disclosure. The provider can receive network metadata including IP addresses.

## Activation by the owner

1. Create a free Formspree account and verify the receiving inbox. Create a form named ReadySetCitizen, choose the verified address and enable spam filtering. Confirm limits, retention policy and domain restrictions.
2. Copy only the public ID after `https://formspree.io/f/`. Never commit recipient addresses, API keys or dashboard credentials.
3. After approval, set `formId` in feedback.js and update the About privacy notice. Test locally using a fictional report. Confirm the API responds with JSON containing `ok: true`, then verify the dashboard and inbox. Check the published form again using synthetic text after deployment.
4. Keep the ID blank if delivery cannot be verified. Review spam and usage monthly. Clear the ID to disable delivery.

Run `python tests/feedback.py` to test the draft and simulated success and failure. This never contacts Formspree.
