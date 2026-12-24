# GitHub Actions Workflows

The repository has one GitHub Actions workflow: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). It runs automated tests and, on eligible runs, checks the live API.

## Triggers

The workflow runs when:

- A commit is pushed to `main`.
- A pull request targeting `main` is opened or updated.
- The workflow is started manually with `workflow_dispatch`.

## Test job

The `test` job runs on Ubuntu with a matrix of Python 3.11 and 3.12. For each version it:

1. Checks out the repository.
2. Sets up the requested Python version.
3. Upgrades `pip` and installs dependencies from `requirements.txt`.
4. Runs `pytest -v` with the repository root on `PYTHONPATH`.

The workflow fails if the test command fails on either Python version.

## Live endpoint check

The `live-endpoint-check` job depends on the `test` job, so it only runs after the tests pass. It runs only for a non-pull-request event on the `main` branch; pull requests do not call the live service.

This job makes read-only requests to the deployed Vercel API. It retries the health check up to three times, then verifies:

- `/health` returns the expected healthy status and raw-post count.
- A Pune analyst search returns the expected single job.
- A Bangalore city filter returns two jobs normalized to Bengaluru.
- A zero job limit returns a `400` response with an error.

These checks validate the live API; this workflow does not deploy the application.
