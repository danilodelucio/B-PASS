#!/usr/bin/env bash
# Validate + build the extension zip with Blender's own builder (flatpak), then
# install it into the real Blender profile.
#   bash build.sh            validate + build + install
#   bash build.sh --zip      validate + build only (dist/B-PASS.zip)
# dist/B-PASS.zip is the file to upload to extensions.blender.org and to attach
# to the GitHub release (fixed name, see README download link).
set -euo pipefail
cd "$(dirname "$0")"
blender() { flatpak run --command=blender org.blender.Blender -b --factory-startup "$@"; }

blender --command extension validate "$PWD"
mkdir -p dist && rm -f dist/*.zip
blender --command extension build --source-dir "$PWD" --output-filepath "$PWD/dist/B-PASS.zip"
blender --command extension validate "$PWD/dist/B-PASS.zip"
echo "built dist/B-PASS.zip"
[[ ${1:-} == --zip ]] && exit 0
blender --command extension install-file -r user_default "$PWD/dist/B-PASS.zip" --enable
