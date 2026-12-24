"""One file for each project page. PAGES maps the page's address under projects/ to its content.

`walk` is the walkthrough at the top (see walk.py), `sections` is what follows below it (see project_page in build.py),
and `preview` says what the picture for shared links shows. Every claim comes from the project's README or code.
Output on these pages was really printed: research/projects/ holds it, with the command and the version.
"""
from importlib import import_module

SLUGS = ['kala', 'hushed', 'news-bot', 'structlens', 'chatroom', 'youtube-downloader', 'tadpole', 'imgedit', 'universal-report-generator', 'vegg', 'web-search-mcp', 'dev-on-demand', 'summarizeflow', 'sensation', 'deepseek-ocr-docker', 'sat-seg', 'pdf-chat', 'overleaf-mcp', 'ghost-job-radar']
PAGES = {slug: import_module('pages.' + slug.replace('-', '_')).PAGE for slug in SLUGS}
