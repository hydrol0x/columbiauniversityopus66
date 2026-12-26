#!/bin/bash
# What the browsers on Windows make of our programs: they draw WebGL through ANGLE with Direct3D 11, and every program goes through Microsoft's compiler (FXC), which refuses things that others take and may need minutes.
# Needs wine64, xvfb and x86_64-w64-mingw32-g++, the headers of EGL and GLES (KHR/, EGL/, GLES2/, GLES3/) and, in a folder, libEGL.dll, libGLESv2.dll and d3dcompiler_47.dll of a browser: they lie in the file
# electron-vVERSION-win32-x64.zip of a release of Electron (versions up to 43 have the first two; github.com/electron/electron/releases).
#   mkdir -p P && ES=1 SHARES=1 INSTMAP=1 NOPICS=1 DUMPSHADERS=P xvfb-run -a ./build/morningside --tier 2 --cooked build-web/cooked2 --shots LIST OUT --size 640 360 --frames 4 --tex 512
#   tools/d3d/run.sh FOLDER_WITH_THE_THREE_DLLS P OUT [draw] [par=4] [first]
# OUT/log.txt: each program, how long it took, and an error if it cannot draw; OUT/calls.txt: every call of the compiler. A program that the compiler refuses ("hr=8...") counts as linked for the browser, and draws nothing. A second
# ps_5_0 for a program when it is drawn with ("thread" is the one of the geometry shaders, gs_5_0) means that all graphics of the browser stand still for so long.
set -e
[ $# -ge 3 ] || { sed -n 2,9p "$0"; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd); D=$(realpath "$1"); P=$(realpath "$2"); mkdir -p "$3"; O=$(realpath "$3"); shift 3; B=$O/bin; mkdir -p "$B"; rm -f "$O"/calls.txt "$O"/*.hlsl; export WINEPREFIX=${WINEPREFIX:-$O/wine} WINEDEBUG=-all
CXX=$(command -v x86_64-w64-mingw32-g++-posix || echo x86_64-w64-mingw32-g++); mkdir -p "$B/inc"; for k in EGL KHR GLES2 GLES3; do [ -d "$B/inc/$k" ] || cp -r "${HEADERS:-/usr/include}/$k" "$B/inc/"; done
$CXX -O1 -std=c++17 -static -I "$B/inc" -o "$B/bench.exe" "$HERE/bench.cpp"; $CXX -O2 -shared -static -o "$B/d3dcompiler_47.dll" "$HERE/proxy.cpp" -Wl,--kill-at; cp "$D/libEGL.dll" "$D/libGLESv2.dll" "$B/"; cp "$D/d3dcompiler_47.dll" "$B/d3dc_real.dll"
win() { echo "Z:$1" | tr / '\\'; }
for f in "$P"/*.fs; do n=$(basename "$f" .fs); q=; grep -q 'aP\b' "$P/$n.vs" || q=full_; echo "$q$(echo "$n" | sed 's/define/_/g' | cut -c1-110)|$(win "$P/$n.vs")|$(win "$f")"; done > "$O/list.txt"
export WINEDLLOVERRIDES="d3dcompiler_47=n;libEGL=n;libGLESv2=n;winemenubuilder.exe=d" D3DC_DIR="$(win "$O")"; [ -d "$WINEPREFIX" ] || xvfb-run -a /usr/lib/wine/wine64 wineboot -i > /dev/null 2>&1 || true
cd "$B"; xvfb-run -a -s "-screen 0 640x480x24" /usr/lib/wine/wine64 bench.exe "$(win "$O/list.txt")" "$@" 2>&1 | tee "$O/log.txt" | grep -v 'WARNING\|warning\|^X conn' || true
echo; echo "refused:"; grep -c 'hr=8' "$O/calls.txt" || true; echo "cannot be drawn with:"; awk '/^(ok|BAD) /{n=$2} /^  draw/ && !/error 0 0/{print n; k++} END{print k+0}' "$O/log.txt"; echo "slowest:"; sed -E 's/.* (ps|vs|gs)_5_0 .* ([0-9.]+)s hr=.*thread=[0-9]+ ([^ ]*).*/\2 s \1 \3/' "$O/calls.txt" | sort -rn | head -12
