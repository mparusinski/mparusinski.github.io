#!/usr/bin/env python
# -*- coding: utf-8 -*- #
from __future__ import unicode_literals
import sys
from importlib import reload
import os

reload(sys)

AUTHOR = u'Michal Parusinski'
SITENAME = u'Michal Parusinski - Personal Site'
SITEURL = 'https://michal.parusinski.me' if os.environ.get('ENV', 'DEV') == 'PRD' else 'http://localhost:8080'
SITELOGO = '/images/profile.jpg'

# Analytics
MATOMO_SITE_ID = 1
MATOMO_URL = "stats.parusinski.me"

PATH = 'content'

TIMEZONE = 'Europe/Paris'

DEFAULT_LANG = u'en'
LOCALE = "en_US.UTF-8"

# Feed generation is usually not desired when developing
FEED_ALL_RSS = 'feeds/all.rss.xml' # To disable during dev
CATEGORY_FEED_RSS = 'feeds/{slug}.rss.xml' # To disable during dev

FEED_ALL_ATOM = None
CATEGORY_FEED_ATOM = None
TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = None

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
    	  ('github', 'https://github.com/mparusinski'),)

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
