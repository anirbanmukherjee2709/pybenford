"""Sphinx configuration for the pybenford documentation site."""

import pybenford

project = "pybenford"
author = "Anirban Mukherjee"
copyright = "2026, Anirban Mukherjee"
release = pybenford.__version__
version = release

extensions = [
    "myst_nb",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.mathjax",
    "sphinx_sitemap",
]

exclude_patterns = ["_build", "jupyter_execute"]
templates_path = ["_templates"]

# MyST / MyST-NB: every page that shows output is executed on every build,
# and any cell error fails the build, so printed results cannot drift.
myst_enable_extensions = ["dollarmath", "colon_fence", "deflist"]
myst_heading_anchors = 3
nb_execution_mode = "force"
nb_execution_raise_on_error = True
nb_execution_timeout = 120
nb_merge_streams = True
nb_render_markdown_format = "myst"  # lets code cells emit Markdown tables

# autodoc: NumPy-style docstrings, signatures from the code
autodoc_member_order = "bysource"
autodoc_typehints = "signature"
napoleon_google_docstring = False
napoleon_numpy_docstring = True

html_theme = "furo"
html_title = "pybenford: Benford's Law in Python"
html_baseurl = "https://anirbanmukherjee2709.github.io/pybenford/"
html_theme_options = {
    "source_repository": "https://github.com/anirbanmukherjee2709/pybenford/",
    "source_branch": "main",
    "source_directory": "docs/site/",
}
sitemap_url_scheme = "{link}"
# search.html is noindex and genindex has no content of its own; listing them
# in the sitemap makes Search Console report errors.
sitemap_excludes = ["search.html", "genindex.html"]
