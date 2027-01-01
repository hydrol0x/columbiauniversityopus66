#!/bin/sh
# LINK=-O1 before it links in a second, for trying out. The maker of heads (docs/OWNHEADS.md): build.sh lab OUT.so      for the tests on this machine;    build.sh page DIR      own.js and own.wasm for the page (needs emscripten). With SIMD: MediaPipe does not run without it either
set -e; H=$(cd "$(dirname "$0")" && pwd); O="$2.o"; F="-std=c++17 -O3 -ffast-math -fno-finite-math-only -Wall -Wno-misleading-indentation -Wno-parentheses -Wno-unused"
objects() { mkdir -p "$O/$1"; for f in "$H"/src/*.cpp; do o="$O/$1/$(basename "$f" .cpp).o"; [ "$o" -nt "$f" ] && [ -z "$(find "$H/src" -name '*.h' -newer "$o")" ] || echo "$f"; done | xargs -r -P 4 -I{} sh -c "$2 $F $3 -c {} -o $O/$1/\$(basename {} .cpp).o"; }
case $1 in
lab) objects lab "${CXX:-g++}" "-march=native -fPIC"; ${CXX:-g++} -shared "$O"/lab/*.o -o "$2";;
page) L="${LINK:--O3} -fno-rtti -s MODULARIZE=1 -s EXPORT_ES6=1 -s ENVIRONMENT=web,worker,node -s ALLOW_MEMORY_GROWTH=1 -s INITIAL_MEMORY=96MB -s MAXIMUM_MEMORY=1GB -s STACK_SIZE=1MB -s FILESYSTEM=0 -s INCOMING_MODULE_JS_API=wasmBinary,print,printErr -s EXPORTED_RUNTIME_METHODS=HEAPU8,UTF8ToString,stringToUTF8"
  mkdir -p "$2"; objects simd em++ -msimd128; em++ $L -msimd128 "$O"/simd/*.o -o "$2/own.js"
  V=$H/../../web/vision; [ ! -d "$V" ] || cp -u "$H"/../../assets/ownhead/*.* "$V/";;      # what it reads belongs to it: an old model.bin beside a new own.wasm refused every photograph as "mixed"
esac
