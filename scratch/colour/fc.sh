S=/tmp/claude-0/s/948675706019/scratchpad; python3 $S/film.py pair $S/colour/e3 tour:904 tour:326 kid:1160 2>&1 | tail -2; mkdir -p $S/colour/e3/off
C=$(python3 -c "import json;print(*json.load(open('$S/refvid/tour.poses.json'))['904'])"); echo "a overcast $C" > $S/colour/e3/one.txt
for f in 0 1; do for es in 0 1; do env FILMCAM=$f $( [ $es = 1 ] && echo ES=1 ) xvfb-run -a ./build/morningside --tex 512 --shots $S/colour/e3/one.txt $S/colour/e3/off/$f$es --size 960 540 --frames 8 2>&1 | grep -iE "error|invalid" ; done; done; ls $S/colour/e3/off/*
