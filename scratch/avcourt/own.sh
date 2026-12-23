#!/bin/bash
# own.sh CMD...: run CMD with a private X server that ends with it
S=/tmp/claude-0/s/948675706019/scratchpad
if ! xdpyinfo -display :1 >/dev/null 2>&1; then Xvfb :177 -screen 0 1920x1200x24 +extension GLX >/dev/null 2>&1 & X=$!; trap 'kill $X 2>/dev/null' EXIT; sleep 1.5; export PATH=$S/avcourt/bin:$PATH; echo "own display"; fi
"$@"
