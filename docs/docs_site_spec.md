# Spec: Documentation Site (Pass 6)

**Status:** Rev 1
**Implementer:** Claude (Ani is sole commit author)
**Baseline:** `main` at `167536e` (0.2.1, release automation merged), CI green,
288 tests, 100% coverage
**Scope:** a Sphinx documentation site under `docs/site/`, built in CI and
deployed to GitHub Pages. No package code changes.

## Why

The package is hard to find. On 2026-12-12 the repo had 5 unique visitors in
14 days (1 from Google), and pybenford was not on Google page 1 for "benford's
law python". The site adds one indexable page per test, each titled for the
query a forensic accountant or auditor would type.

## Decisions (Ani, 2026-12-12)

- Tool: Sphinx + Furo + MyST-NB. MkDocs was rejected because MkDocs 2.0 drops
  plugins and breaks Material for MkDocs, and Material only gets critical fixes
  until 2027-05-05.
- Hosting: GitHub Pages, deployed by Actions. Ani turns this on once:
  Settings > Pages > Source: GitHub Actions.
- Docs dependencies go in a PEP 735 `[dependency-groups] docs` table, not a
  published extra. Install with `pip install -e ".[plot]" --group docs`
  (pip >= 25.1).

## Read-first instructions

1. Read this spec, `README.md`, `src/pybenford/__init__.py`, `core.py`, and the
   result classes in `statistics.py` and `utils.py`.
2. Baseline gate: `pytest -q`, `ruff check src tests`,
   `ruff format --check src tests`, `mypy src`. STOP if red.

## Guardrails

- **Every output block is generated at build time.** Pages that show output
  are MyST-NB notebooks (`file_format: mystnb`), executed on every build
  (`nb_execution_mode = "force"`). A cell that raises fails the build
  (`nb_execution_raise_on_error = True`). No hand-typed output anywhere.
- **No invented numbers or citations.** Thresholds come from
  `pybenford.constants` (rendered from the code, not retyped where practical)
  or from Nigrini (2012), with chapter and page taken from the text in the
  project knowledge folder. Running page footers in that text fall at the end
  of each page, so cite the page whose footer follows the quoted passage.
- **No roadmap claims.** Do not mention future versions or planned features.
- **Describe what the code does.** Where pybenford differs from the book's
  notation (for example, `MantissaArcResult.L2` is the length of the mean
  vector and `p_value` is the upper tail), say so on the page.
- Signatures come from `inspect.signature` or autodoc, never from memory.
- The build runs with `-W --keep-going`: any Sphinx warning fails CI.

## Task A: site skeleton (`docs/site/`)

- `conf.py`: extensions `myst_nb`, `sphinx.ext.autodoc`,
  `sphinx.ext.napoleon` (NumPy style), `sphinx.ext.mathjax`, `sphinx_sitemap`.
  Theme `furo`. `html_baseurl = "https://anirbanmukherjee2709.github.io/pybenford/"`,
  `sitemap_url_scheme = "{link}"`. Version read from `pybenford.__version__`.
- MyST extensions: `dollarmath`, `colon_fence`, `deflist`.
- Each page carries a front-matter `html_meta.description` written for search
  results (under 160 characters).

## Task B: pages

| Page | Executed | Query it targets |
|------|----------|------------------|
| `index.md` | no | benford's law python |
| `install.md` | no | install pybenford |
| `quickstart.md` | yes | benford analysis python example |
| `data-preparation.md` | yes | data profile, sign filter, warnings |
| `tests/first-digit.md` | yes | first digit test |
| `tests/second-digit.md` | yes | second digit test |
| `tests/third-digit.md` | yes | third digit test |
| `tests/first-two-digits.md` | yes | first-two digits test |
| `tests/first-three-digits.md` | yes | first-three digits test |
| `tests/last-two-digits.md` | yes | last-two digits test |
| `tests/second-order.md` | yes | second-order test |
| `tests/summation.md` | yes | summation test |
| `tests/distortion-factor.md` | yes | distortion factor model |
| `tests/mantissa-arc.md` | yes | mantissa arc test |
| `tests/number-duplication.md` | yes | number duplication test |
| `conformity/mad.md` | yes (thresholds table from constants) | MAD conformity levels |
| `conformity/z-chi-square-ks.md` | no | z-statistic, chi-square, K-S |
| `api.md` | autodoc | pybenford API |
| `references.md` | no | |

Every executed test page: load the 3,144 county records (`SUMLEV == "050"`)
with the same code as the README, run the test, `print(result)`, draw the
matching plot. A hidden setup cell changes the working directory to
`examples/data/` so the visible code matches what a reader runs.

Deferred (not in this pass): comparison page against benford_py and
benfordslaw. Its claims must come from running both packages; that is a
separate pass. Done in Pass 8: `docs/comparison_page_spec.md`.

## Task C: build and deploy

- `pyproject.toml`: `[dependency-groups] docs` with exact pins; `Documentation`
  URL points at the Pages site.
- `.github/workflows/docs.yml`: on pull requests to `main`, build only; on
  pushes to `main` (and manual dispatch), build then deploy with
  `actions/upload-pages-artifact@v5` and `actions/deploy-pages@v5`.
  Workflow-level permissions `contents: read`; `pages: write` and
  `id-token: write` only on the deploy job. Python 3.13 (Sphinx 9.2 needs it).
  Does not touch `ci.yml` or `release.yml`.
- `.gitignore`: `docs/_build/`.
- README: one link to the docs site.

## Validation gate

1. `sphinx-build -W --keep-going -b html docs/site docs/_build/html` passes.
2. Grep the built HTML for every output block and spot-check against a direct
   `python -c` run of the same call.
3. `pytest -q`, `ruff check src tests docs/site/conf.py`,
   `ruff format --check src tests docs/site/conf.py`, `mypy src` all pass.

## Ani's steps after merge

1. Settings > Pages > Source: GitHub Actions (before merging, or the first
   deploy on `main` fails).
2. Optional: set the repo "Website" field to the docs URL, and submit
   `sitemap.xml` in Google Search Console.
