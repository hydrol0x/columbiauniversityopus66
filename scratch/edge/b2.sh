#!/bin/bash
cmake -S . -B build -G Ninja > /dev/null; ninja -C build 2>&1 | grep -E "error|warning: unused|Linking|FAILED" | head; echo "s overcast 61.39 -.56 47.72 -3.188 33.09 55.5" > /tmp/e.txt; ./build/morningside --tex 512 --shots /tmp/e.txt /tmp/eee --size 640 360 --frames 2 2>&1 | grep -v -i scatter | grep -E "corner|error|ERROR|0:|gpu setup" | head -20
