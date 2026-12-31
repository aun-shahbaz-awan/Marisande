#!/bin/sh
# Compress every *.raw.glb in public/m. Light-map coordinates need 16 bits.
cd "$(dirname "$0")/../public/m" || exit 1
for f in ${@:-*.raw.glb}; do o="${f%.raw.glb}.glb"; npx gltf-transform meshopt "$f" "$o" --level medium --quantize-position 14 --quantize-normal 8 --quantize-texcoord 16 >/dev/null && ls -la "$o" | awk '{print $5,$9}'; done
