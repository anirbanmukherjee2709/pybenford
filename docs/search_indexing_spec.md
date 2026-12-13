# Spec: Search indexing for the docs site (Pass 9)

## Why

The docs site (Pass 6) is live but not yet known to Google. A GitHub Pages
project site (`<user>.github.io/pybenford/`) can only be a URL-prefix property
in Google Search Console, verified by an HTML file or a meta tag on the home
page. This pass ships the verification and fixes the gaps found in an audit of
the built site.

## Audit of the built site (main a4813a8)

- Every page has a `<title>` ending in `html_title` and a canonical link from
  `html_baseurl`. No change.
- Every page except `references.md` has a meta description. Add one.
- `sitemap.xml` lists 22 URLs, including `search.html` (which Sphinx marks
  `noindex`) and `genindex.html` (no content of its own). Search Console
  reports a submitted URL marked noindex as an error. Exclude both.
- `robots.txt`: crawlers read it only at the host root
  (`anirbanmukherjee2709.github.io/robots.txt`), which this repo does not
  serve. Nothing to ship here.

## Changes

- `docs/site/index.md`: add `google-site-verification` to `myst.html_meta`
  (the token Search Console issued for the property
  `https://anirbanmukherjee2709.github.io/pybenford/`). The tag must stay
  after verification.
- `docs/site/conf.py`: `sitemap_excludes = ["search.html", "genindex.html"]`
  (sphinx-sitemap >= 2.6; pinned 2.9.1).
- `docs/site/references.md`: add a meta description.

## After merge (manual, in Search Console)

1. Wait for the Docs workflow to deploy, then click Verify.
2. Sitemaps: submit `sitemap.xml`.
3. URL inspection: request indexing for the home page and `comparison.html`.

## Validation gate

1. `sphinx-build -W --keep-going -b html docs/site docs/_build/html` passes.
2. Built `index.html` contains the verification meta tag; `sitemap.xml` has
   20 URLs and no `search.html` or `genindex.html`; `references.html` has a
   meta description.
3. `pytest -q`, `ruff check src tests docs/site/conf.py`,
   `ruff format --check src tests docs/site/conf.py`, `mypy src` pass.
