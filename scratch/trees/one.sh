. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null; ninja -C build 2>&1 | grep -E "error|Linking"; R=$PWD python3 $T/pairs.py pc -f 8 -t 512 276 280 288 276h 288h 306 284 292 2>&1 | grep -v Trace
