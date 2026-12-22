#!/bin/bash
# shoot.sh TREE LIST OUTDIR W H FRAMES : render a list with the morningside of TREE
cd $1; [ -x build/morningside ] || (cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache; ninja -C build) > /tmp/b.log 2>&1; mkdir -p $3; MEASURE=1 xvfb-run -a -s "-screen 0 1920x1080x24" ./build/morningside --tex ${TEX:-1024} --shots $2 $3 --size $4 $5 --frames $6 > $3/log.txt 2>&1; echo "rc $?"; tail -2 $3/log.txt; ls $3 | wc -l
