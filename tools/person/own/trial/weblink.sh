#!/bin/bash
# links the engine of the trial for browsers
. /opt/emsdk/emsdk_env.sh >/dev/null 2>&1; cd /work/face/engine/tree; O=$(ls build-web/o/*.o)
em++ -O3 -msimd128 $O -o build-web/engine.js -Wl,--gc-sections -Wl,--wrap=stbi_load_from_memory -s USE_GLFW=3 -s MIN_WEBGL_VERSION=2 -s MAX_WEBGL_VERSION=2 -s ALLOW_MEMORY_GROWTH=1 -s MAXIMUM_MEMORY=2GB -s INITIAL_MEMORY=64MB -s MEMORY_GROWTH_GEOMETRIC_STEP=0.05 -s STACK_SIZE=1MB \
  -s EXPORTED_FUNCTIONS=_malloc,_free -s EXPORTED_RUNTIME_METHODS=ccall,UTF8ToString,HEAPU8,HEAPF32 -s INVOKE_RUN=0 -s MODULARIZE=1 -s EXPORT_ES6=1 -s EXPORT_NAME=createEngine -s ENVIRONMENT=web -s INCOMING_MODULE_JS_API=canvas,wasmBinary,print,printErr,locateFile,onAbort -Wl,--error-limit=0
