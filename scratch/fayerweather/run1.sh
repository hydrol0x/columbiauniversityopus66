# blender models named in $1, build, then rank of the seconds in $2 into dir $3, then shots list $4 into dir $3
S=/tmp/claude-0/s/948675706019/scratchpad; F=$S/fayerweather
[ -n "$1" ] && blender -b --python tools/blender/b_fayerweather.py -- $F/mdl $1 2>&1 | grep -E "MODEL|Error" && for m in $1; do cp $F/mdl/$m.mdl assets/models/; done
ninja -C build 2>&1 | grep -E "error|FAILED" ; [ -n "$2" ] && python3 tools/video_match.py rank $F/$3 $2 | tail -12
[ -n "$4" ] && xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $F/$4 $F/$3 --size 960 540 --frames 6 | tail -1
