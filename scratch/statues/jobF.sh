#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd $S/statues; date
timeout 280 python3 shots.py out2.jpg 256 254 264 426 430 434 436 440 446 684 382 372 1052 1148 lionface=-46.2,62.4,48.0,-138.7,18,45 martel=37.8,150.5,48.2,20.3,5,28 alma=-.5,-58.6,47.3,90,17,42 belle=135.4,-66.5,50.3,8,15,45 points=147,-21,50,159,-3,35 moore=-69.1,51,47.8,90,-3,35 1192 2>&1 | tail -3; date
