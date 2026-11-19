"""Client-side redirect stubs for old WordPress permalinks and legacy URLs.

GitHub Pages cannot issue HTTP 3xx redirects, so for every source path we
emit a small noindex HTML stub (meta refresh + JS + fallback link) at both
``<src>.html`` and ``<src>/index.html`` -- Pages resolves ``/src`` to the
former and ``/src/`` to the latter.

Post redirects are derived automatically from each article's date and slug,
so ``/YYYY/MM/DD/<slug>/`` (WordPress permalink structure) forwards to the
Pelican article URL. Page and legacy redirects are declared explicitly in
the ``REDIRECTS`` setting (source path without leading/trailing slash ->
target path).
"""

import logging
import os

from pelican import signals
from pelican.generators import ArticlesGenerator

logger = logging.getLogger(__name__)

STUB = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url=/{target}">
  <title>Redirecting</title>
  <script>window.location.replace("/{target}");</script>
</head>
<body>
  <p>You are being redirected to <a href="/{target}">/{target}</a>.</p>
</body>
</html>
"""

# filled by collect_articles (all_generators_finalized), used by
# write_redirects (finalized, i.e. after the output has been written)
_state = {}


def collect_articles(generators):
    for g in generators:
        if isinstance(g, ArticlesGenerator):
            _state["articles"] = list(g.articles)
            _state["settings"] = g.settings
            _state["output_path"] = g.output_path


def _write_stub(output_path, src, target):
    for rel in (f"{src}.html", os.path.join(src, "index.html")):
        dest = os.path.join(output_path, rel)
        if os.path.exists(dest):
            # never overwrite a real page emitted by Pelican
            logger.debug("redirect stub skipped, file exists: %s", dest)
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(STUB.format(target=target))
        logger.info("redirect: /%s -> /%s", rel, target)


def write_redirects(pelican):
    redirects = dict(pelican.settings.get("REDIRECTS", {}))
    # WordPress date-based permalinks for posts, from article metadata
    for article in _state.get("articles", []):
        src = f"{article.date:%Y/%m/%d}/{article.slug}"
        redirects.setdefault(src, article.url)
    output_path = pelican.output_path
    for src, target in redirects.items():
        _write_stub(output_path, src, target)


def register():
    signals.all_generators_finalized.connect(collect_articles)
    signals.finalized.connect(write_redirects)
