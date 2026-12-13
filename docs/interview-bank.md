# Interview content preparation — Update 6

Draft content is in interview/bank.json: 42 original illustrative prompts, 42 alternate phrasings, 11 categories, 2 fictional applicant profiles, and references to 7 official USCIS pages. Source research date: 2026-12-12.

Official USCIS search excerpts confirmed application review, spoken English assessment during the eligibility interview, sworn testimony, and the option of asking an officer to repeat or rephrase. Direct retrieval of the full USCIS pages failed in the research environment. Do not present this bank as verified wording from current Form N-400 or a transcript of actual interviews. Before release, review the current form edition and instructions, USCIS demonstration resources and full policy text against each category; record the edition and review date. No anecdotal interview transcripts were collected in this batch.

## Intended integration
- Use stable prompt IDs and categories, with prompt, rephrase and coaching fields. Source topics point to the source map; they are thematic references, not exact quotations.
- Load fictional profiles locally, with a visible indication that the profile is fictional. A profile_field refers to a fact in the selected profile. Only ask conditional prompts if the condition matches. Do not require or retain actual addresses, names, immigration records, or sensitive transcripts.
- For profile prompts, compare only against the fictional scenario. For conversation prompts, check relevance and clarity rather than a fixed answer. For simulated eligibility language, evaluate understanding only, never immigration eligibility or whether a yes/no answer is desirable. Make coaching optional; accept reasonable grammar and accent variations.
- Reuse existing civics, reading and writing banks for test sections. Do not duplicate official questions or infer test exemptions.
- Repeat/rephrase on request and use follow-up questions when context supports them. Keep the user in control of recording, transcription review and retries. No microphone or AI service is enabled by this data.
- Start with a deterministic guided interview; defer full conversational engine, UI, browser tests and deployment to Codex after speech and onboarding work.

## Validation
The generator checked unique prompt IDs, nonempty wording/coaching, source keys and required profile fields for all applicable fictional profiles. A standalone Python validation test is included for future CI. Content review, acoustic tests and application integration are pending.

## Next tasks (ChatGPT)
Expand the source review using official materials and public interview accounts, label anecdotal evidence separately, and check sensitive question phrasing against the current form. Expand fictional profiles and conversation scenarios only after content review. Keep each batch isolated from production changes.
