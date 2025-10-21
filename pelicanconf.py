#!/usr/bin/env python
# -*- coding: utf-8 -*- #
from __future__ import unicode_literals
import sys
from importlib import reload
import os
from datetime import datetime

reload(sys)

AUTHOR = u'Michal Parusinski'
SITENAME = u'Michal Parusinski'
SITESUBTITLE = u'Senior Software and ML Engineer'
SITEDESCRIPTION = u'Personal Blog'
SITEURL = 'https://michal.parusinski.me' if os.environ.get('ENV', 'DEV') == 'PRD' else 'http://localhost:8080'
SITELOGO = SITEURL + '/images/profile.jpg'
FAVICON = SITEURL + '/images/favicon.ico'

# Visual style
BROWSER_COLOR = "#333333"
ROBOTS = "index, follow"

# Copyright and legal stuff
CC_LICENSE = {
    "name": "Creative Commons Attribution-NonCommercial-ShareAlike",
    "version": "4.0",
    "slug": "by-nc-sa"
}
COPYRIGHT_YEAR = datetime.now().year

# Analytics
MATOMO_SITE_ID = 1
MATOMO_URL = "stats.parusinski.me"

PATH = 'content'

TIMEZONE = 'Europe/Paris'

DEFAULT_LANG = u'en'
OG_LOCALE = "en_IE"
LOCALE = "en_IE.UTF-8"

FEED_ALL_RSS = 'feeds/all.rss.xml'
CATEGORY_FEED_RSS = 'feeds/{slug}.rss.xml'
FEED_ALL_ATOM = 'feeds/all.atom.xml'
CATEGORY_FEED_ATOM = 'feeds/{slug}.atom.xml'

EXTRA_PATH_METADATA = {
    'extra/robots.txt': { 'path': 'robots.txt' }
}
STATIC_PATH = ['extra/robots.txt']
STATIC_PATHS = ['images', 'pdfs']

# Blogroll
# LINKS = (('Pelican', 'http://getpelican.com/'),
#         ('Python.org', 'http://python.org/'),)

# Social widget
SOCIAL = (('linkedin', 'https://www.linkedin.com/in/michal-parusinski-b7b18458/'),
    	  ('github', 'https://github.com/mparusinski'),
          ('rss', '/feeds/all.atom.xml'),
          ('mastodon', 'https://ieji.de/@mparus'))

MAIN_MENU = True
MENUITEMS = (('Archives', '/archives.html'),
             ('Categories', '/categories.html'),
             ('Tags', '/tags.html'))


DEFAULT_PAGINATION = 10

DELETE_OUTPUT_DIRECTORY = False
# Uncomment following line if you want document-relative URLs when developing
# RELATIVE_URLS = True

THEME = os.environ.get("PELICAN_THEME", "../pelican-themes/Flex")
MARKDOWN = {
    'extension_configs': {
        'markdown.extensions.extra': {},
        'markdown.extensions.admonition': {},
        'markdown.extensions.codehilite': {
            'css_class': 'highlight'
        },
        'markdown.extensions.meta': {},
        'smarty' : {
            'smart_angled_quotes' : 'true'
        },
        'markdown.extensions.toc': {
            'permalink': 'true',
        },
    }
}
