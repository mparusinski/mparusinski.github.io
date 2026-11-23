# Agent instructions

## Setup

- Use Nix flakes: `nix develop` (dev shell: Pelican, Flex theme, pre-commit
  hooks), `nix run` (dev server on :8000), `nix build` (site into ./result)
- Git LFS is required after cloning: `git lfs install && git lfs fetch`

## Content rules

- Prefer Markdown over reStructuredText (rst) for new files; do not delete
  or convert existing .rst files
- Articles in content/ are written by the human — only check them (spelling,
  grammar, style, consistency); see .agents/skills/spell-check/SKILL.md
- Leave README.md in the human's own words; only suggest changes unless the
  human explicitly asks for an edit

## Commits and publishing

- Use conventional commit messages (feat:, fix:, docs:, refactor:, ...);
  the commitizen pre-commit hook enforces this
- Publish by pushing the build to the gh-pages branch (ghp-import), as
  documented in README.md — do not write into the prd-output submodule
