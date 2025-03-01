Title: How to check all my projects on Github have local clones
Date: 2025-02-11 12:00
Category: git
Tags: git, github
Slug: manage-db-users-with-nix
Authors: Michal Parusinski
Summary: Checking if I have all my Github projects have clones somewhere.
Status: draft

What if Github were to go away tomorrow? Technically
we won't lose much as git clone contain all the history;
only Github specific stuff will be lost (issues). 
However it assumes every project you have on Github
is cloned somewhere. I will explain how to check this
using [fd](https://github.com/sharkdp/fd)
,[onefetch](https://github.com/o2sh/onefetch),
[jq](https://jqlang.org/) and
[Github CLI](https://cli.github.com/).

# Finding git repos locally

`fd` s a program to find entries in your filesystem. 
It is a simple, fast and user-friendly alternative to find.

All (non bare) git clones have a subdirectory inside them 
called `.git`. And inside this folder there is a file called
`config`.

So we can simply search all these

```bash
fd -pgH '**/.git/config'
```

We use the `-p` flag to match on whole path
instead of the filename; `-g` to use glob 
patterns instead of regex; and `-H` to search
hidden files and folders because `.git` is a 
hidden folder.

This should give us something like this

```bash
```

# Using `onefetch` to inspect Git repos

Onefetch is a command-line Git information tool 
that displays project information for a local 
Git repository directly to your terminal.
Normally used to display human friendly output
it can be instructed to output robot friendly 
output like JSON.

Instead of this :

You can get this :

By issuing the command `onefetch --output json`

# Parsing JSON commands

You can parse JSON in the command line using `jq`.
Simply pipe the of any command to it. For instance
`onefetch --output json | jq`.

By default `jq` will do highlighting but it can be used
to apply JSON paths to select specific data :

```bash
onefetch --output json | jq '.infoFields[].UrlInfo.repoUrl | select ( . != null )'
```

This gives us the URL of the main remote of a git repository.

# Using GitHub CLI

# Summary


For more articles about Nix and NixOS the following 
RSS feed is available over [here](/feeds/nix.rss.xml).
