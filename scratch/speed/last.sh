S=/tmp/claude-0/s/948675706019/scratchpad
cmp shaders/frame.glsl /dev/shm/bin_mn/shaders/frame.glsl && echo "same shaders as mn"
python3 $S/speed/spots.py imn iq $S/speed/out/before_after.jpg 01_plaza 1300 500 1200 19_revson 1200 760 1200 24_evewalk 1300 500 1200 29_crown 560 800 1100
python3 $S/speed/dual.py 3200 1800 40 2 q mn m | cut -c1-140
