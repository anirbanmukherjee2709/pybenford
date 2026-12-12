# Spec: Release Automation (Pass 5, publish-on-tag)

**Status:** Rev 1
**Implementer:** Claude Code (Ani is sole commit author)
**Baseline:** `main` at `0ff8005` (0.2.1 released), CI green, 288 tests, 100% coverage
**Scope:** a GitHub Actions workflow that builds, checks and publishes to PyPI
when a `vX.Y.Z` tag is pushed, using PyPI trusted publishing (OIDC, no stored
token); bump action versions in `ci.yml`. No package code changes.

## Why

The 0.2.1 upload failed twice on local tooling (twine 6.2.0 rejecting
Metadata-Version 2.5, then a token pasted without its `pypi-` prefix). A tag-driven
workflow removes the local twine and the token from the release path.

## Read-first instructions

1. Read this spec, `.github/workflows/ci.yml`, `pyproject.toml`, `CHANGELOG.md`.
2. Baseline gate: `pytest -q` (288 passed, 100%), `ruff check src tests`,
   `ruff format --check src tests`, `mypy src`. STOP if red.

## Guardrails

- Never publish a real version to test this. PyPI versions are permanent.
- No secrets, no API tokens: the publish job authenticates by OIDC only.
- `id-token: write` only on the publish job; workflow-level permissions stay
  `contents: read`.
- Action versions verified against each action's GitHub "latest release" on
  2026-12-12: `actions/checkout` v7.0.1, `actions/setup-python` v7.1.0,
  `actions/upload-artifact` v7.0.2, `actions/download-artifact` v8.0.2,
  `pypa/gh-action-pypi-publish` v1.14.3 (referenced as `release/v1`, as PyPA
  documents). Breaking notes checked: checkout v7 blocks fork checkout under
  `pull_request_target`/`workflow_run` (not used here); setup-python v7 removes
  the `pip-install` input (not used); download-artifact v8 errors on digest
  mismatch by default (desired).

## Task A: `.github/workflows/release.yml`

Triggers: `push` of tags matching `v*.*.*`, and `pull_request` to `main` (so
the build and checks are exercised on every PR without publishing).

Job `build` (all triggers):
1. Checkout with `fetch-depth: 0` and `persist-credentials: false`.
2. Python 3.13; `pip install build "twine>=7.0"`.
3. `python -m build`, then `twine check --strict dist/*`.
4. Smoke test: install the built wheel into a fresh venv and assert
   `pybenford.__version__` equals the `pyproject.toml` version.
5. On tag pushes only, guards (fail the run, publish nothing):
   - the tag minus its leading `v` equals the `pyproject.toml` version;
   - the tagged commit is an ancestor of `origin/main`;
   - `CHANGELOG.md` has a `## [X.Y.Z]` heading for that version.
6. Upload `dist/` as artifact `dist`.

Job `publish-pypi` (tag pushes only; `needs: build`):
- `environment: { name: pypi, url: https://pypi.org/p/pybenford }`
- `permissions: id-token: write`
- download `dist`, then `pypa/gh-action-pypi-publish@release/v1` with no
  username/password. Attestations stay on (the action default).

Job `github-release` (tag pushes only; `needs: publish-pypi`):
- `permissions: contents: write`
- Extract the `## [X.Y.Z]` section of `CHANGELOG.md` as the notes and run
  `gh release create vX.Y.Z dist/* --title "pybenford X.Y.Z" --notes-file ... --verify-tag`.
- This job is Ani's choice (see open decision); it can be dropped without
  touching the other two.

## Task B: `ci.yml`

`actions/checkout@v4` to `@v7`, `actions/setup-python@v5` to `@v7`. Nothing else.

## Verification without publishing

- `actionlint` on both workflows.
- Local dry run of the build job's shell: build, `twine check --strict`, wheel
  smoke test, and each guard against both a matching and a mismatching tag.
- On the PR: the `build` job runs for real; `publish-pypi` and
  `github-release` show as skipped.
- Unverifiable until the next real tag: the OIDC exchange with PyPI (needs
  Ani's trusted-publisher registration), the environment gate, and
  `gh release create` from Actions.

## Ani's one-time setup (after merge, before the next tag)

1. PyPI: project pybenford, Manage, Publishing, add a GitHub publisher with
   owner `anirbanmukherjee2709`, repository `pybenford`, workflow `release.yml`,
   environment `pypi`.
2. Optional, recommended: GitHub repo Settings, Environments, `pypi`, add
   Ani as a required reviewer so every publish waits for one click.

## Release process after this lands

Bump `pyproject.toml`, date the CHANGELOG section, merge to `main`, then
`git tag -a vX.Y.Z -m "pybenford X.Y.Z" && git push origin vX.Y.Z`. The
workflow does the build, checks, PyPI upload and GitHub Release.

## Open decision for Ani

Should the workflow also create the GitHub Release (notes from the CHANGELOG)?
Recommended yes: it removes the last manual step. Implemented as a separate job
so it is easy to drop.

## Done criteria

- Gate green; actionlint clean; local dry run passes and the guards fail on a
  mismatching tag.
- Commits: (1) this spec, (2) workflows.
