#!/bin/sh
# Builds the browser version into build-web/site. Needs emscripten (3.1 or newer), Python with Pillow, and a finished native build in build/.
set -e
cd "$(dirname "$0")/.."; mkdir -p build-web/site
python3 tools/check_shaders.py
for f in src/*.cpp; do o=build-web/$(basename "$f" .cpp).o; if [ ! -f "$o" ] || [ "$f" -nt "$o" ] || [ -n "$(find src -name '*.h' -newer "$o" | head -1)" ]; then echo "$f"; fi; done |
  xargs -r -P "$(nproc)" -I{} sh -c 'em++ -std=c++17 -O2 -ffast-math -msimd128 -c -Isrc -Ithird_party -DASSET_ROOT="\"/\"" {} -o build-web/$(basename {} .cpp).o'
# The linker would fold all that builds the world into one huge function; a browser then needs gigabytes for minutes to optimise it.
em++ -O2 build-web/*.o -o build-web/site/engine.js -s BINARYEN_EXTRA_PASSES=--one-caller-inline-max-function-size=2000 -s USE_GLFW=3 -s MIN_WEBGL_VERSION=2 -s MAX_WEBGL_VERSION=2 -s ALLOW_MEMORY_GROWTH=1 -s MAXIMUM_MEMORY=4GB -s INITIAL_MEMORY=512MB -s FORCE_FILESYSTEM=1 \
  -s EXPORTED_FUNCTIONS=_web_start,_web_light,_web_pose,_malloc,_free -s EXPORTED_RUNTIME_METHODS=FS,ccall -s INVOKE_RUN=0 -s MODULARIZE=1 -s EXPORT_NAME=createEngine -s ENVIRONMENT=web
# Above 2 GB this emscripten hands buffer addresses to WebGL as negative numbers.
sed -i -E 's/(HEAPU8,usage,)data,size\)/\1data>>>0,size>>>0)/; s/(bufferSubData\(target,offset,HEAPU8,)data,size\)/\1data>>>0,size>>>0)/; s/(border,HEAPU8,)data,imageSize\)/\1data>>>0,imageSize)/g' build-web/site/engine.js
grep -q 'HEAPU8,usage,data>>>0' build-web/site/engine.js
python3 tools/web_bundle.py
tools/fetch_vision.sh web/vision; [ web/bodies/7.bin -nt assets/person/cast.bin ] && [ web/bodies/7.bin -nt tools/person/web_bodies.py ] || python3 tools/person/web_bodies.py web/bodies      # what avatar.js finds a face with, and the bodies for its portraits: both belong to web/ and are copied with it
cp web/index.html build-web/site/index.html
