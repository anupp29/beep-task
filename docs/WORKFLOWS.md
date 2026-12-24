# CI/CD Workflows

## Overview
This repository uses GitHub Actions to automate testing and endpoint verification. The workflow file `.github/workflows/ci.yml` defines two key jobs:
1. `test` - Runs unit, API, and edge-case tests across Python 3.11 and 3.12
2. `live-endpoint-check` - Verifies live Vercel deployment endpoints

## Test Job
```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.11", "3.12"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install dependencies
        run: python -m pip install --upgrade pip && pip install -r requirements.txt
      - name: Run unit, API, and edge-case tests
        env:
          PYTHONPATH: .
        run: pytest -v
```

## Live Endpoint Check
The `live-endpoint-check` job runs only when:
- It's a push to main
- Not a pull request
- After the test job completes

It verifies:
1. `/health` endpoint returns 200 OK
2. `/jobs?city=Pune&q=analyst` returns 1 job with ID "J156"
3. `/jobs?city=bangalore&limit=2` returns 2 jobs in Bengaluru
4. `/jobs?limit=0` returns 400 error

This ensures our Vercel deployment is functioning correctly.