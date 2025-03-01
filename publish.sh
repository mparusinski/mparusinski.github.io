#!/usr/bin/env nix-shell
#! nix-shell -i bash 

set -x
# cd to the directory of the script
cd "$(dirname "$0")"

# Generate prd-output
ENV=PRD pelican content -o prd-output -s pelicanconf.py

# Add and commit changes
pushd prd-output
git add **.html **.css **.xml **.png tag/*.html
git commit -m "$(date)"

# Push changes
git push origin master

# Return to the original directory
popd
git add prd-output
git commit -m "Publish: $(date)"
set +x
