#!/bin/bash
# Builds src/headmath.cpp, what the engine makes of a player's own head, into web/ownhead/headmath.wasm for the page's worker (web/headworker.js) and the door (web/ownhead/look.js). Needs emscripten: em++ in the PATH, or EMSDK=folder of the emsdk.
set -e
cd "$(dirname "$0")/../../.."; command -v em++ > /dev/null || . "${EMSDK:-/opt/emsdk}/emsdk_env.sh" > /dev/null 2>&1; mkdir -p web/ownhead
em++ -std=c++17 -O3 -ffast-math -msimd128 -fno-exceptions -fno-rtti -Isrc -Ithird_party tools/person/own/headwasm.cpp src/headmath.cpp src/headgrow.cpp src/headlite.cpp src/blocks4.cpp -o web/ownhead/headmath_wasm.mjs -s MODULARIZE=1 -s EXPORT_ES6=1 -s EXPORT_NAME=headWasm -s ENVIRONMENT=web,worker,node -s ALLOW_MEMORY_GROWTH=1 -s INITIAL_MEMORY=32MB -s MAXIMUM_MEMORY=512MB -s FILESYSTEM=0 -s MALLOC=emmalloc -s EXPORTED_FUNCTIONS=_malloc,_free -s EXPORTED_RUNTIME_METHODS=HEAPU8
mv web/ownhead/headmath_wasm.wasm web/ownhead/headmath.wasm; sed -i 's/headmath_wasm\.wasm/headmath.wasm/g' web/ownhead/headmath_wasm.mjs; mv web/ownhead/headmath_wasm.mjs web/ownhead/headmath_wasm.js; ls -la web/ownhead/headmath*
