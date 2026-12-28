# Hermes Acceptance Lab

A **public, synthetic-only qualification lab** for exercising GitHub
workflows: branches, pull requests, and required status checks.

## What this is

- A disposable fixture repository containing one tiny Python module and a
  standard-library `unittest` suite.
- A single GitHub Actions workflow that runs those tests on Python 3.13.
- Nothing else. No secrets, no deployment, no external services, no
  private project material, and no real user data.

## What this is not

This repository is not a product, a library, or a dependency. It carries no
licence-worthy code and no operational meaning. It exists to be created,
branched, opened against, and discarded.

## Layout

```
acceptance_lab/        tiny Python module (stdlib only)
  __init__.py
  stats.py
tests/                 unittest suite
  test_stats.py
.github/workflows/     continuous integration
  acceptance-tests.yml
```

## Run the tests locally

Python 3.13 is expected; any Python 3.10+ works for this fixture.

```sh
python3 -m unittest discover -v
```

Expected: six tests, all passing.

## Continuous integration

`.github/workflows/acceptance-tests.yml` runs on pushes and pull requests.
Its single test job is named `acceptance-tests` and exercises Python 3.13
with the standard library only — no third-party packages are installed.

If branch protection is ever configured on this repository, the required
status check name to look for is exactly `acceptance-tests`.
