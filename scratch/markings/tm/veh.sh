#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; VEHDUMP=$S/markings/tm/out/veh.txt xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt >/dev/null 2>&1; ls -la $S/markings/tm/out/veh.txt
