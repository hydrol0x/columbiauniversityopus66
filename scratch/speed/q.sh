#!/bin/bash
# q.sh W H N [COUNT]: quick timing in the present tree
export VGL_READBACK=none QUICK=$3; [ -n "$4" ] && export COUNT=$4
xvfb-run -a ./build/morningside --bench --size $1 $2 2>&1 | grep -E "^GPU ms|\| [0-9.]+ [0-9.]+$|counted|error|undecl" 
