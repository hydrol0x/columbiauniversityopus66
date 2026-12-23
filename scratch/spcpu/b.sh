#!/bin/bash
# b.sh: configure and build, say what is wrong, fail if it did
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache >/dev/null; ninja -C build > /dev/shm/nj_$$ 2>&1; c=$?; grep -E 'error|FAILED|warning: unused' /dev/shm/nj_$$ | head -20; rm -f /dev/shm/nj_$$; [ $c = 0 ] && echo built; exit $c
