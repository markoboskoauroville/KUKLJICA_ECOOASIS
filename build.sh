#!/usr/bin/env bash
set -euo pipefail
rm -rf dist && mkdir -p dist
cp index.html image-fullscreen.js dist/
cp -r img dist/
cp -r tri dist/
cp -r mantra dist/
cp -r community dist/
cp -r dalmatian-works dist/
cp -r model3d dist/
cp _headers dist/
touch dist/.nojekyll
[ -f dist/index.html ] || { echo "FATAL: index.html missing from dist"; exit 1; }
if [ -e dist/arhiva ]; then echo "FATAL: arhiva je u dist/, to se ne objavljuje"; exit 1; fi

echo "built dist/ — $(find dist -type f | wc -l) files, $(du -sh dist | cut -f1)"
