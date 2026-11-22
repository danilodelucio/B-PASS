#!/usr/bin/env bash
# Zip the add-on (no lab/, no .git) and install it into the real Blender profile (flatpak).
#   bash build.sh            build + install
#   bash build.sh --zip      build only (dist/B-PASS.zip)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p dist && rm -f dist/*.zip
zip -qr dist/B-PASS.zip . -x '.git/*' 'lab/*' 'dist/*' '*__pycache__*' 'build.sh' '.gitignore' '*.md' 'docs/*'
echo "built dist/B-PASS.zip"
[[ ${1:-} == --zip ]] && exit 0
flatpak run --command=blender org.blender.Blender -b --factory-startup \
  --command extension install-file -r user_default "$PWD/dist/B-PASS.zip" --enable
