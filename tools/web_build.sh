#!/bin/sh
# Builds the browser version into build-web/site: the engine without anything that builds the world, the world cooked for every tier by the finished native build in build/, and the page.
# Needs emscripten (3.1.60 or newer), Python with Pillow and NumPy. Building the world and writing it down as it is (build-web/cooked3) takes a minute or two and 8 GB, each tier made from that three minutes and 4 GB; without a
# graphics card start it with "xvfb-run -a". TIERS="0 1" cooks only these; KEEP3=1 takes the build-web/cooked3 that is there, with its far squares; SKIPCOOK=1 takes all blocks that are there.
set -e
cd "$(dirname "$0")/.."; mkdir -p build-web/o build-web/site
python3 tools/check_shaders.py
# what makes buildings, their rooms, trees and streets stays at home; of the files that are named so, these also take part in the walk
KEEP="area_traffic area_vehicles area_riverside area_riders area_shades b_chapel_inside"
LIST=$(for f in src/*.cpp third_party/meshoptimizer/*codec.cpp; do n=$(basename "$f" .cpp); case "$n" in b_*|area_*) case " $KEEP " in *" $n "*) echo "$f";; esac;; flora_lawns|masonry_test|pushplates|surface_test|in_*|inside_kit|inside_things|inside_bake) ;; *) echo "$f";; esac; done)
CXX="em++"; command -v ccache > /dev/null && CXX="ccache em++"
FLAGS="-std=c++17 -O3 -ffast-math -fno-strict-aliasing -msimd128 -Isrc -Ithird_party"      # no-strict-aliasing: in some twenty places y and z are read past x ((&v.x)[c]); clang made wrong code of one of them, and the camera sat in the head (shut.cpp)
for f in $LIST; do o=build-web/o/$(basename "$f" .cpp).o; if [ ! -f "$o" ] || [ "$f" -nt "$o" ] || [ -n "$(find src third_party -name '*.h' -newer "$o" | head -1)" ]; then echo "$f"; fi; done |
  xargs -r -P "${JOBS:-$(nproc)}" -I{} sh -c "$CXX $FLAGS -c {} -o build-web/o/\$(basename {} .cpp).o"
O=$(for f in $LIST; do echo build-web/o/$(basename "$f" .cpp).o; done)
em++ -O3 -msimd128 $O -o build-web/engine.js -Wl,--gc-sections -Wl,--wrap=stbi_load_from_memory -s USE_GLFW=3 -s MIN_WEBGL_VERSION=2 -s MAX_WEBGL_VERSION=2 -s ALLOW_MEMORY_GROWTH=1 -s MAXIMUM_MEMORY=2GB -s INITIAL_MEMORY=64MB -s MEMORY_GROWTH_GEOMETRIC_STEP=0.05 -s STACK_SIZE=1MB \
  -s EXPORTED_FUNCTIONS=_malloc,_free -s EXPORTED_RUNTIME_METHODS=ccall,UTF8ToString,HEAPU8,HEAPF32 -s INVOKE_RUN=0 -s MODULARIZE=1 -s EXPORT_ES6=1 -s EXPORT_NAME=createEngine -s ENVIRONMENT=web -s INCOMING_MODULE_JS_API=canvas,wasmBinary,print,printErr,locateFile,onAbort -Wl,--error-limit=0 ${LINK:-}
# what the page's helpers do (src/press_module.cpp): the same files with the same flags, without a page's script of their own
for f in third_party/brotli/common/*.c third_party/brotli/dec/*.c; do emcc -O3 -Ithird_party/brotli/include -c $f -o build-web/o/brotli_$(basename $f .c).o; done      # the unpacker (src/tight.h)
em++ $FLAGS -Ithird_party/brotli/include -DPRESS_MODULE src/press_module.cpp src/tight.cpp build-web/o/brotli_*.o build-web/o/press.o build-web/o/blocks4.o build-web/o/detail.o -o build-web/press.wasm --no-entry -s STANDALONE_WASM=1 -s ALLOW_MEMORY_GROWTH=1 -s MAXIMUM_MEMORY=256MB -s INITIAL_MEMORY=2MB -s STACK_SIZE=256KB -s FILESYSTEM=0
if [ -z "$SKIPCOOK" ]; then
  export NOPICS=1; [ -n "$KEEP3" ] && [ -f build-web/cooked3/world.blk ] || build/morningside --cook build-web/cooked 3
  # what stands farther off (docs/FAR.md), made from the same world: most of an hour the first time, later only what has changed (build-web/farkeep). Without it (NOFAR=1) every tier keeps light versions of the still world, half a gigabyte more on the graphics card
  [ -n "$NOFAR" ] || [ -f build-web/cooked3/far.blk ] || { mkdir -p build-web/farkeep; FARKEEP=build-web/farkeep build/morningside --far build-web/cooked3 build-web/cooked3; build/morningside --plants build-web/cooked3 build-web/cooked3; }
  [ ! -f build-web/cooked3/far.blk ] || [ -f build-web/cooked3/shade1.blk ] || build/morningside --shades build-web/cooked3 build-web/cooked3      # what throws the shadows of the far squares: some seconds
  for t in ${TIERS:-0 1 2}; do build/morningside --tex 128 --cooked build-web/cooked3 --cook build-web/cooked "$t"; done      # one program after the other: none needs more than one tier takes
fi
# which pieces the first picture shows, on each date (Renderer::gateLists); telephones are held upright
for t in 0 1 2; do d=build-web/cooked$t; if [ -d $d ] && { [ ! -f $d/gate.txt ] || [ $d/world.blk -nt $d/gate.txt ]; }; then printf 'gate golden 0 -98 1.7 90 2 %s\ngates %s/gate.txt\n' $([ $t = 0 ] && echo 80 || echo 62) $d > build-web/gate_view.txt; build/morningside --tier $t --cooked $d --tex 128 --size $([ $t = 0 ] && echo 180 390 || echo 320 180) --frames 2 --shots build-web/gate_view.txt build-web/gate_view > /dev/null; cmp -s $d/gate.txt.things assets/world/gate$t.txt || echo "the first picture of tier $t needs other things than assets/world/gate$t.txt says: copy $d/gate.txt.things there before the next cook, and it will be lighter"; fi; done
python3 tools/web_bundle.py
tools/fetch_vision.sh web/vision; [ web/bodies/7.bin -nt assets/person/cast.bin ] && [ web/bodies/7.bin -nt tools/person/web_bodies.py ] || python3 tools/person/web_bodies.py web/bodies      # what avatar.js finds a face with, and the bodies for its portraits: both belong to web/ and are copied with it
tools/ownhead/build.sh page build-web/ownhead; cp build-web/ownhead/own.js build-web/ownhead/own.wasm web/ownhead/      # the sums of the maker of heads
tools/licences.sh; (cd web && tar cf - --exclude=./dev --exclude=./test .) | tar xf - -C build-web/site      # the page
# players' own heads (web/ownhead/README.md): what all of them share (assets/ownhead/shared/README.md)
FACE=assets/ownhead/shared; mkdir -p build-web/site/ownhead; cp $FACE/face.bin build-web/site/ownhead/; python3 -c "
import sys; from PIL import Image
for n, s in (('skin_n', 2048), ('fine_0eye_n', 1024), ('fine_1hair_n', 1024)): Image.open(f'{sys.argv[1]}/{n}.jpg').convert('RGB').resize((s, s), Image.LANCZOS).save(f'build-web/site/ownhead/{n}.jpg', quality=88)" $FACE
