---
name: spell-check
description: Load when the user asks to proofread, spell-check, or grammar-check a Pelican article in this repo (content/ directory, .md or .rst, British English). Do not load for unrelated editing tasks.
license: MIT
user-invocable: true
allowed-tools: read_file write_file edit bash ask_user_question
---

# Spell-check a Pelican article

Review a user-specified article in `content/` and fix **prose** mistakes only,
preserving all other content. It checks and fixes:

- Spelling mistakes, assuming British English (en-gb) — the repo's `typos`
  hook is configured for en-gb in `_typos.toml`.
- Grammar mistakes.
- Inconsistencies such as different capitalisation of the same word across
  the document.

## No git

Do **not** run any git commands while loading or using this skill — no
`git status`, `git diff`, `git log`, `git add`, `git commit`, etc.
Version control is handled by the user separately. Use plain file
reads/writes and the spell-check tools only.

## Workflow

1. Confirm which article to review (a path under `content/`, `.md` or
   `.rst`) with the user if it was not explicitly given.
2. Read the file with `read_file`.
3. Run the repo's spell checker on it: `typos <path>` (or
   `pre-commit run typos --files <path>`), which honours `_typos.toml`.
   `./spell_check.sh <path>` (aspell) is a fallback when aspell is installed.
4. Apply only clear-cut corrections with `edit`. For ambiguous words (names,
   jargon, intentional spellings) ask with `ask_user_question` before
   changing anything.

## Content-preserving rules — prose only

Never modify:

- fenced code blocks or inline code spans
- link and image URLs, `{filename}` / `{static}` references, image paths
- the metadata header (`Title:`, `Date:`, `Modified:`, `Slug:`, `Tags:`,
  `Summary:`, ... in Markdown; `:field:` lines in reStructuredText)
- rst directives and roles, raw HTML blocks, and anything under
  `content/extra/`
- file names, slugs, and dates

If a line contains `<!-- spellcheck-ignore -->`, leave it untouched
(`_typos.toml` skips such lines).

## Report

Summarise the review as a short list of corrections (before → after).
Do not paste the whole file contents.
