"""One file for each project page. PAGES maps the page's address under projects/ to its content.

The keys are those of PROJECT_PAGES in content.py, plus `walk`, the walkthrough at the top (see walk.py), and
`preview`, which says what the picture for shared links shows. Every claim comes from the project's README or code.
Output on these pages was really printed: research/projects/ holds it, with the command and the version.
"""
from importlib import import_module

SLUGS = ['kala', 'hushed', 'news-bot', 'structlens', 'chatroom', 'youtube-downloader', 'tadpole', 'imgedit', 'universal-report-generator', 'vegg', 'web-search-mcp', 'dev-on-demand', 'summarizeflow', 'sensation', 'deepseek-ocr-docker', 'sat-seg']
PAGES = {slug: import_module('pages.' + slug.replace('-', '_')).PAGE for slug in SLUGS}
