#!/usr/bin/env python
import os
import sys
from datetime import datetime
from importlib import reload

reload(sys)

AUTHOR = "Michal Parusinski"
SITENAME = "Michal Parusinski"
# The Flex theme's sidebar logo uses SITETITLE for the <img> alt/title;
# without this it renders alt="" on every page.
SITETITLE = SITENAME
SITESUBTITLE = """
Software engineer 💻️ by daylight ☀️
Graphical artist 🎨 by moonlight 🌙
"""
SITEDESCRIPTION = "Personal Blog"
SITEURL = (
    "https://michal.parusinski.me"
    if os.environ.get("ENV", "DEV") == "PRD"
    else "http://127.0.0.1:8000"
)
SITELOGO = SITEURL + "/images/profile.jpg"
FAVICON = SITEURL + "/images/favicon.ico"
FAVICON_SVG = SITEURL + "/images/favicon.svg"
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

EXTRA_PATH_METADATA = {"extra/robots.txt": {"path": "robots.txt"}}
STATIC_PATH = ["extra/robots.txt"]
STATIC_PATHS = ["images", "pdfs"]

# Redirect stubs (old WordPress permalinks and legacy page URLs) are
# generated at build time by the vendored plugin in plugins/redirects.py.
PLUGIN_PATHS = ["plugins"]
PLUGINS = ["redirects"]
# source path (no leading/trailing slash) -> target path
REDIRECTS = {
    # WordPress page permalinks (/about/, /contact/, /privacy-policy/,
    # /publications/ -- publications content now lives on the about page)
    "about": "pages/about.html",
    "contact": "pages/about.html",
    "privacy-policy": "pages/privacy-policy.html",
    "publications": "pages/about.html",
    # legacy Pelican page URLs
    "pages/about-me": "pages/about.html",
    "pages/contact": "pages/about.html",
    "pages/cv": "pages/about.html",
    "pages/publications": "pages/about.html",
    # WP permalink for this post uses 2025-10-25, while the repo article
    # keeps its original Date of 2024-10-25 (auto-derivation would use the
    # latter), so the WP URL is declared explicitly here
    "2025/10/25/managing-secrets-in-nix-using-agenix": "managing-secrets-in-nix-using-agenix.html",
}
# Post redirects (/YYYY/MM/DD/<slug>/) are derived automatically from
# article metadata by the plugin.

# Blogroll
# LINKS = (('Pelican', 'http://getpelican.com/'),
#         ('Python.org', 'http://python.org/'),)

# Social widget
SOCIAL = (
    ("envelope", "mailto:michal@parusinski.me"),
    ("linkedin", "https://www.linkedin.com/in/michalparusinski/"),
    ("github", "https://github.com/mparusinski"),
    ("rss", "/feeds/all.atom.xml"),
    ("mastodon", "https://mastodon.art/@mparus"),
    ("instagram", "https://www.instagram.com/michalparusinski/"),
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
# Local templates searched before the theme's (e.g. partial/icon.html
# adds the SVG favicon alongside the ICO fallback).
THEME_TEMPLATES_OVERRIDES = ["templates"]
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
