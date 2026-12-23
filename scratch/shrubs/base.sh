#!/bin/bash
# builds the main version without the shrubs and takes the same pictures (ninja, morningside, video_match)
S=/tmp/claude-0/s/948675706019/scratchpad; cd $S/shrubs_main; . $S/env.sh; export POSES=/tmp/claude-0/s/948675706019/scratchpad/shrubs/poses_mine.json
[ -f build/build.ninja ] || cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release > /dev/null; ninja -C build | tail -1
mkdir -p $S/shrubs/main; o=$1; shift
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/shrubs/$o $S/shrubs/main --size 1600 900 --frames 12 > $S/shrubs/main.shots.txt 2>&1
[ -n "$1" ] && python3 tools/video_match.py rank $S/shrubs/main "$@" > $S/shrubs/main.txt 2>&1
exit 0
