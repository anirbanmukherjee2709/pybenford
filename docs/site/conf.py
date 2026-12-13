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
    # GitHub icon in the footer of every page, linking to the repository root.
    "footer_icons": [
        {
            "name": "GitHub",
            "url": "https://github.com/anirbanmukherjee2709/pybenford",
            "html": """
                <svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 16 16">
                    <path fill-rule="evenodd" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z"></path>
                </svg>
            """,
            "class": "",
        },
    ],
}
sitemap_url_scheme = "{link}"
# search.html is noindex and genindex has no content of its own; listing them
# in the sitemap makes Search Console report errors.
sitemap_excludes = ["search.html", "genindex.html"]
