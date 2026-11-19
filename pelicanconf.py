#!/usr/bin/env python
import os
import sys
from datetime import datetime
from importlib import reload

reload(sys)

AUTHOR = "Michal Parusinski"
SITENAME = "Michal Parusinski"
SITESUBTITLE = "Senior Software and ML Engineer"
SITEDESCRIPTION = "Personal Blog"
SITEURL = (
    "https://michal.parusinski.me"
    if os.environ.get("ENV", "DEV") == "PRD"
    else "http://127.0.1:8000"
)
SITELOGO = SITEURL + "/images/profile.jpg"
FAVICON = SITEURL + "/images/favicon.ico"
TYPOGRIFY = True

# Visual style
BROWSER_COLOR = "#333333"
ROBOTS = "index, follow"

# Copyright and legal stuff
CC_LICENSE = {
    "name": "Creative Commons Attribution-ShareAlike",
    "version": "4.0",
    "slug": "by-sa",
}
COPYRIGHT_YEAR = datetime.now().year

PATH = "content"

TIMEZONE = "Europe/Paris"

DEFAULT_LANG = "en"
OG_LOCALE = "en_IE"
LOCALE = "en_IE.UTF-8"

FEED_ALL_RSS = "feeds/all.rss.xml"
CATEGORY_FEED_RSS = "feeds/{slug}.rss.xml"
FEED_ALL_ATOM = "feeds/all.atom.xml"
CATEGORY_FEED_ATOM = "feeds/{slug}.atom.xml"

EXTRA_PATH_METADATA = {
    "extra/robots.txt": {"path": "robots.txt"},
    # removed/renamed pages keep their old URLs as redirect stubs.
    # The .txt suffix keeps Pelican from reading a stub as a content page;
    # each stub is copied verbatim to its target path.
    "extra/contact-redirect.html.txt": {"path": "pages/contact.html"},
    "extra/about-me-redirect.html.txt": {"path": "pages/about-me.html"},
    "extra/cv-redirect.html.txt": {"path": "pages/cv.html"},
    # short URLs for the about page: /about and /about/ (GitHub Pages
    # resolves /about to about.html and /about/ to about/index.html)
    "extra/about-redirect.html.txt": {"path": "about.html"},
    "extra/about-index-redirect.html.txt": {"path": "about/index.html"},
}
STATIC_PATH = [
    "extra/robots.txt",
    "extra/contact-redirect.html.txt",
    "extra/about-me-redirect.html.txt",
    "extra/cv-redirect.html.txt",
    "extra/about-redirect.html.txt",
    "extra/about-index-redirect.html.txt",
]
STATIC_PATHS = [
    "images",
    "pdfs",
    "extra/robots.txt",
    "extra/contact-redirect.html.txt",
    "extra/about-me-redirect.html.txt",
    "extra/cv-redirect.html.txt",
    "extra/about-redirect.html.txt",
    "extra/about-index-redirect.html.txt",
]

# Blogroll
# LINKS = (('Pelican', 'http://getpelican.com/'),
#         ('Python.org', 'http://python.org/'),)

# Social widget
SOCIAL = (
    ("linkedin", "https://www.linkedin.com/in/michal-parusinski-b7b18458/"),
    ("github", "https://github.com/mparusinski"),
    ("rss", "/feeds/all.atom.xml"),
    ("mastodon", "https://ieji.de/@mparus"),
)

MAIN_MENU = True
MENUITEMS = (
    ("Archives", "/archives.html"),
    ("Categories", "/categories.html"),
    ("Tags", "/tags.html"),
)


DEFAULT_PAGINATION = 10

DELETE_OUTPUT_DIRECTORY = False
# Uncomment following line if you want document-relative URLs when developing
# RELATIVE_URLS = True

THEME = os.environ.get("PELICAN_THEME", "themes/Flex")
MARKDOWN = {
    "extension_configs": {
        "markdown.extensions.extra": {},
        "markdown.extensions.admonition": {},
        "markdown.extensions.codehilite": {"css_class": "highlight"},
        "markdown.extensions.meta": {},
        "smarty": {"smart_angled_quotes": "true"},
        "markdown.extensions.toc": {
            "permalink": "true",
        },
    }
}
