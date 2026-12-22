#!/bin/bash
# sh.sh LIST OUT [W H] : stills with morningside
. /tmp/claude-0/s/948675706019/scratchpad/env.sh
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex ${TEX:-1024} --shots $1 $2 --size ${3:-1280} ${4:-720} --frames ${N:-6} 2>&1 | tail -${TAIL:-3}
