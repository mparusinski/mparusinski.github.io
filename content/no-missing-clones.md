Title: How to check all my projects on GitHub have local clones
Date: 2025-02-11 12:00
Category: git
Tags: git, github
Slug: manage-db-users-with-nix
Authors: Michal Parusinski
Summary: Checking if I have all my GitHub projects have clones somewhere.
Status: draft

What if GitHub were to go away tomorrow? Technically
we won't lose much as a git clone contains all the history;
only GitHub specific stuff will be lost (issues).
However it assumes every project you have on GitHub
is cloned somewhere. I will explain how to check this
using [fd](https://github.com/sharkdp/fd)
,[onefetch](https://github.com/o2sh/onefetch),
[jq](https://jqlang.org/) and
[GitHub CLI](https://cli.github.com/).

# Finding git repos locally

`fd` is a program to find entries in your filesystem.
It is a simple, fast and user-friendly alternative to find.

All (non bare) git clones have a sub-directory inside them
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
Simply pipe the output of any command to it. For instance
`onefetch --output json | jq`.

By default `jq` will do highlighting but it can be used
to apply JSON paths to select specific data :

```bash
onefetch --output json | jq '.infoFields[].UrlInfo.repoUrl | select ( . != null )'
```

This gives us the URL of the main remote of a git repository.

# Using GitHub CLI

GitHub CLI allows you to fetch information from GitHub. To get the list
of repositories you own run the command

```bash
gh repo list <username>
```

replacing `<username>` with your GitHub username.

To provide a machine readable output specify the `--json`
option with the fields of interest (here `sshUrl`).

```bash
gh repo list mparusinski --json sshUrl | jq '.[].sshUrl'
```

# Putting everything together

```bash
#!/usr/bin/env bash

GIT_CLONES=$(for i in `fd -pgH '**/.git/config'`; do
    GIT_HIDDEN="$(dirname "$i")"
    GIT_MAIN="$(dirname "$GIT_HIDDEN")"
    pushd $GIT_MAIN > /dev/null
    onefetch --output json \
        | jq '.infoFields[].UrlInfo.repoUrl \
        | select ( . != null )'
    popd > /dev/null
done)

GITHUB=$(gh repo list mparusinski --json sshUrl | jq '.[].sshUrl')

echo $GIT_CLONES | tr " " "\n" | sort > .first
echo $GITHUB | tr " " "\n" | sort > .second
diff .first .second

rm .first .second
```
