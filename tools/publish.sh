#!/usr/bin/env bash
# Build the site and publish it to the gh-pages branch (GitHub Pages),
# with the date included in the commit message.
#
# Run inside the Nix dev shell (provides ghp-import):
#
#   nix develop --command tools/publish.sh
set -euo pipefail

cd "$(dirname "$0")/.."

nix build

ghp-import result -p -f -c michal.parusinski.me \
  -m "publish: update site ($(date +%Y-%m-%d))"
