#!/usr/bin/env bash
# Assembles dist/ from committed files. Needs no packages.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist
cp -r site dist
cp -r tomb_kings/stl tomb_kings/preview dist/
