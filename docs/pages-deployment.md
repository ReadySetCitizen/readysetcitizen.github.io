# Pages artifact recovery

Run 49261890917 uploaded successfully, but deployment initially saw no artifact. A rerun then uploaded a second `github-pages` artifact under the same run ID; the deploy action rejects multiple matching artifacts.

For the existing failed run, start a **new** run using Actions → Publish ReadySetCitizen → Run workflow → main. Do not select Re-run all jobs on that run again. Starting this workflow publishes the current main branch and requires owner deployment approval. No artifact deletion is necessary.

The prepared workflow fix names uploads with both `github.run_id` and `github.run_attempt` and passes the identical name to deployment. Before deployment, a read-only API check waits for that exact, unexpired artifact to become visible. The check stops after ten requests, separated by three seconds, and rejects duplicate matches. It never deletes artifacts or starts a deployment itself. The six-hour schedule, concurrency group and site build are unchanged.

Validation used mocked API responses for immediate and delayed visibility, older duplicate artifacts, expiration, timeout and duplicate rejection. YAML parsing verified matching upload/deploy names and step order. A real Actions run and live-site verification remain pending owner approval.
