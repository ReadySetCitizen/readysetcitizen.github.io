// Upload completion can precede visibility through the Actions REST API.
module.exports = async ({github, context, core, wait = ms => new Promise(resolve => setTimeout(resolve, ms))}) => {
  const name = process.env.PAGES_ARTIFACT_NAME;
  if (!name) throw new Error('PAGES_ARTIFACT_NAME is required');
  for (let attempt = 1; attempt <= 10; attempt++) {
    const artifacts = await github.paginate(github.rest.actions.listWorkflowRunArtifacts, {
      ...context.repo, run_id: context.runId, per_page: 100
    });
    const matches = artifacts.filter(artifact => artifact.name === name && !artifact.expired);
    if (matches.length === 1) {
      core.info(`Pages artifact is available: ${name}`);
      return;
    }
    if (matches.length > 1) throw new Error(`Multiple Pages artifacts found for ${name}`);
    if (attempt < 10) {
      core.info(`Waiting for Pages artifact visibility (${attempt}/10)`);
      await wait(3000);
    }
  }
  throw new Error(`Pages artifact ${name} was not visible after 10 checks; deployment was not started`);
};
