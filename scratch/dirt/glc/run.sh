#!/bin/bash
D=/tmp/claude-0/s/948675706019/scratchpad/dirt/glc; g++ -O1 -std=c++17 -Isrc -Iexternal -I. $(find . -path ./build -prune -o -name GL -type d -print | head -1 | sed 's|/GL$||;s|^|-I|') $D/glc.cpp src/gl.cpp -o /tmp/glc_dirt -lglfw -ldl 2>&1 | head -20; xvfb-run -a /tmp/glc_dirt "$@"
