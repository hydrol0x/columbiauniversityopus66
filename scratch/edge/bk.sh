#!/bin/bash
ninja -C build | tail -1; mkdir -p assets/bake; for c in $1; do BAKECELL=$c ./build/morningside --bake overcast 2>&1 | grep -E "gi|bake"; done; ls -la assets/bake/gi0_overcast.pak
