# Prerequisites

Make sure you have Git LFS and Nix (with flakes enabled) installed

```bash
git lfs install
git lfs fetch
```

Clone the project

```bash
git clone --recursive git@github.com:mparusinski/mparusinski.github.io-src.git
cd mparusinski.github.io-src
```

# Run locally

Enter the Nix dev shell (provides Pelican, the Flex theme and the
pre-commit hooks):

```bash
nix develop
```

Start the live-reloading dev server on http://localhost:8000:

```bash
nix run
```

# Build and publish

Build the static site into `./result` (uses `publishconf.py`):

```bash
nix build
```

Publish to GitHub Pages by syncing the build into the `prd-output`
submodule (the `mparusinski.github.io` repository) and pushing it:

```bash
cp -r result/* prd-output/
git -C prd-output add -A
git -C prd-output commit -m "publish: update site"
git -C prd-output push
```

# AI Policy

This describe my philosophy regarding the use of AI in general:

> Human facing stuff should be made by humans. Machine facing stuff can be made by machines

In general any article, media, user documentation including this README.md file will be written
by a human (me). I will allow the following exceptions:
- Spell, syntax, grammar, general inconsistency checking and similar reviews.
- Updating metadata (like last edited date), flagging out of date content and fixing code sections.

Backend aspects, like CI/CD, scripts, maintaining the development environment will sometimes
be made using an AI. All changes will be reviewed manually by a human.

# References

1. [https://rsip22.github.io/blog/create-a-blog-with-pelican-and-github-pages.html](https://rsip22.github.io/blog/create-a-blog-with-pelican-and-github-pages.html)
