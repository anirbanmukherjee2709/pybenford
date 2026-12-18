# Spec: CITATION.cff

## Why

Zenodo's record for v0.3.1 lists the creator as the GitHub login
`anirbanmukherjee2709`, so anyone citing the DOI cites a handle, not a name.
Zenodo reads `CITATION.cff` from the repository root when a release is
archived, unless a `.zenodo.json` exists (it does not here), in which case
`.zenodo.json` wins and `CITATION.cff` is ignored (Zenodo help, "CITATION.cff
file" and support article 96). GitHub also reads the file to show a "Cite this
repository" box on the repo page.

## Change

Add `CITATION.cff` (CFF 1.2.0) at the repository root:

- author: Anirban Mukherjee (family and given names, matching `pyproject.toml`)
- `doi`: the concept DOI `10.5281/zenodo.25192345`, which resolves to the
  latest version
- title, abstract (the `pyproject.toml` description), license MIT,
  `repository-code`, `url` (docs site), keywords from `pyproject.toml`

`version` and `date-released` are left out on purpose: Zenodo takes the version
from the release tag, and a hard-coded version would go stale on the next
release unless it is bumped every time. No ORCID or affiliation: none on record.

The v0.3.1 Zenodo record is not changed by this; the author name applies from
the next release that Zenodo archives.

## Validation gate

1. `cffconvert --validate` passes.
2. No code change: `pytest -q`, `ruff check src tests`,
   `ruff format --check src tests`, `mypy src` unchanged and passing.
