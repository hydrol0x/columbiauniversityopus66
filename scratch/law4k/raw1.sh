#!/bin/bash
# one direct render to see what the program says (morningside)
uptime; free -g | sed -n 2p; ps aux --sort=-%cpu | head -14 | cut -c1-150
time (echo "t overcast 158.6 -21.2 49.8 1.92 6.8 55.5 -0.57" | MEASURE=1 LP_NUM_THREADS=3 timeout 150 xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots - /tmp/lawraw --size 640 360 --frames 2 2>&1 | tail -12)
