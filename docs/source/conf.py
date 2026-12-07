# Configuration file for the Sphinx documentation builder.

# -- Project information

project = 'PlatformIO CH32V'
copyright = '2023-2026, Community-PIO-CH32V'
author = 'Community-PIO-CH32V'

release = 'develop'
version = 'develop'

# -- General configuration

extensions = [
    'sphinx.ext.intersphinx',
    'sphinxcontrib.jquery',
    'sphinx_copybutton',
    'sphinx_reredirects',
]

intersphinx_mapping = {
    'python': ('https://docs.python.org/3/', None),
}
intersphinx_disabled_domains = ['std']

templates_path = ['_templates']
exclude_patterns = []

# The pages had file names with spaces until the restructuring of 2026-12.
# Old links (from issues, forums, the platform README) keep working.
redirects = {
    "installation": "getting-started/installation.html",
    "quick start for development boards": "hardware/development-boards.html",
    "quick starts/ch32v307 evt": "../hardware/development-boards.html",
    "quick starts/weact ch573f": "../hardware/development-boards.html",
    "quick starts/weact ch582f": "../hardware/development-boards.html",
    "board selection": "hardware/boards.html",
    "building": "usage/building.html",
    "uploading": "usage/uploading.html",
    "debugging": "usage/debugging.html",
    "clock source configuration": "usage/clock.html",
    "general build options": "usage/building.html",
    "none os sdk": "frameworks/noneos-sdk.html",
    "freertos": "frameworks/rtos.html",
    "harmony liteos": "frameworks/rtos.html",
    "rt thread": "frameworks/rtos.html",
    "tenctentos": "frameworks/rtos.html",
}

# -- Options for HTML output

html_theme = 'sphinx_rtd_theme'
html_theme_options = {
    'navigation_depth': 3,
    'collapse_navigation': False,
}
html_static_path = ['_static']
html_css_files = ['custom.css']
html_context = {
    'display_github': True,
    'github_user': 'Community-PIO-CH32V',
    'github_repo': 'docs',
    'github_version': 'main',
    'conf_py_path': '/docs/source/',
}

# -- Options for EPUB output
epub_show_urls = 'footnote'


# sphinx-reredirects writes "none%20os%20sdk.html", but the old pages were
# "none os sdk.html" (a browser asks for none%20os%20sdk.html, which the
# server decodes). Rename the redirect pages to the old names.
def _unquote_redirect_pages(app, exception):
    import os
    from urllib.parse import unquote
    if exception or app.builder.format != "html":
        return
    for root, dirs, files in os.walk(app.outdir, topdown=False):
        for name in files + dirs:
            if "%20" in name:
                os.replace(os.path.join(root, name), os.path.join(root, unquote(name)))


def setup(app):
    # after sphinx-reredirects, which also runs at build-finished
    app.connect("build-finished", _unquote_redirect_pages, priority=900)
