# Spec: Project links on the docs site (Pass 10)

## Why

Google has indexed the docs home page and `comparison.html`, but not the PyPI
project page (`site:pypi.org/project/pybenford` returned nothing on
2026-12-13, while the PyPI pages of eight other Benford packages are indexed).
The docs site does not link to PyPI, to the GitHub repository root, or to the
Kaggle notebook. Links from GitHub READMEs are `rel="nofollow"`, so the docs
site, which is verified in Search Console, is the one indexed page we control
that can point Google at the repository and the PyPI page.

## Changes

- `docs/site/index.md`: add a short "Project links" section after the
  Quickstart paragraph, with links to the GitHub repository, the PyPI page and
  the Kaggle notebook
  (`https://www.kaggle.com/code/anmukherjee/benford-s-law-forensic-workflow-in-python`).
  Anchor text names pybenford.
- `docs/site/install.md`: one line above the install commands linking to the
  PyPI page.
- `docs/site/conf.py`: Furo `footer_icons` with a GitHub icon linking to the
  repository root, so every page links to it. SVG is the one in Furo's
  documentation.

No code, test or package change. No release needed: the site deploys from
main.

## Validation gate

1. `sphinx-build -W --keep-going -b html docs/site docs/_build/html` passes.
2. Built `index.html` contains links to the repository, PyPI and Kaggle, and
   still contains the `google-site-verification` meta tag; every built page has
   the footer link to `https://github.com/anirbanmukherjee2709/pybenford`.
3. `pytest -q`, `ruff check src tests docs/site/conf.py`,
   `ruff format --check src tests docs/site/conf.py`, `mypy src` pass.
