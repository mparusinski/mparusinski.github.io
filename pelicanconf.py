#!/usr/bin/env python
# -*- coding: utf-8 -*- #
from __future__ import unicode_literals
import sys
reload(sys)
sys.setdefaultencoding("utf-8")

AUTHOR = u'Michal Parusinski'
SITENAME = u'Michal Parusinski - Personal Site'
SITEURL = 'https://michal.parusinski.me' # To disable during dev
# SITEURL = 'http://127.0.0.1:8080' # To enable for dev
SITELOGO = '/images/profile.jpg'
GOOGLE_ANALYTICS = "UA-132336188-1"

PATH = 'content'

TIMEZONE = 'Europe/Paris'

DEFAULT_LANG = u'en'
LOCALE = "en_US.UTF-8"

# Feed generation is usually not desired when developing
FEED_ALL_RSS = 'feeds/all.rss.xml' # To disable during dev
CATEGORY_FEED_RSS = 'feeds/%s.rss.xml' # To disable during dev

FEED_ALL_ATOM = None
CATEGORY_FEED_ATOM = None
TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None

EXTRA_PATH_METADATA = {
    'extra/robots.txt': { 'path': 'robots.txt' }
}
STATIC_PATH = ['extra/robots.txt']

# Blogroll
# LINKS = (('Pelican', 'http://getpelican.com/'),
#         ('Python.org', 'http://python.org/'),)

# Social widget
SOCIAL = (('linkedin', 'https://www.linkedin.com/in/michal-parusinski-b7b18458/'),
    	  ('github', 'https://github.com/mparusinski'),)

DEFAULT_PAGINATION = 10

DELETE_OUTPUT_DIRECTORY = False
# Uncomment following line if you want document-relative URLs when developing
#RELATIVE_URLS = True

THEME = "/home/michalparusinski/Development/pelican-themes/Flex"
