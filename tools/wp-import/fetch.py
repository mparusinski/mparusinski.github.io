#!/usr/bin/env python3
"""Fetch content from the WordPress site's REST API into a local cache.

Usage:
    python3 tools/wp-import/fetch.py [cache-dir]

The cache (JSON files) is consumed by convert.py. Defaults to
.wpwp-import-cache/ in the repository root (git-ignored).
"""

import json
import os
import sys
import urllib.parse
import urllib.request

BASE = "https://michal.parusinski.me"
DEFAULT_CACHE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    ".wp-import-cache",
)


def get(path, params=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "wp-import/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main():
    cache = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CACHE
    os.makedirs(cache, exist_ok=True)

    lists = {
        "posts": get(
            "/wp-json/wp/v2/posts",
            {"per_page": 100, "_fields": "id,date,modified,slug,title,link,status"},
        ),
        "pages": get(
            "/wp-json/wp/v2/pages",
            {"per_page": 100, "_fields": "id,date,modified,slug,title,link,status"},
        ),
        "categories": get("/wp-json/wp/v2/categories", {"per_page": 100}),
        "tags": get("/wp-json/wp/v2/tags", {"per_page": 100}),
        "media": get(
            "/wp-json/wp/v2/media",
            {"per_page": 100, "_fields": "id,date,source_url,slug,mime_type"},
        ),
    }
    for name, data in lists.items():
        with open(os.path.join(cache, f"{name}.json"), "w") as f:
            json.dump(data, f, indent=1)
        print(f"{name}: {len(data)} items")

    fields = "id,date,modified,slug,title,content,categories,tags,featured_media,author"
    for kind in ("posts", "pages"):
        for item in lists[kind]:
            full = get(f"/wp-json/wp/v2/{kind}/{item['id']}", {"_fields": fields})
            with open(os.path.join(cache, f"{kind[:-1]}-{item['id']}.json"), "w") as f:
                json.dump(full, f, indent=1)
        print(f"{kind}: fetched full content")


if __name__ == "__main__":
    main()
