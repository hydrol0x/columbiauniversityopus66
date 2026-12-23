S=/tmp/claude-0/s/948675706019/scratchpad; export VIEWS=/dev/shm/v3.txt; grep -E "29_crown|24_evewalk|19_revson|01_plaza" $S/speed/views.txt > $VIEWS; wc -l < $VIEWS
for v in mn mp; do rm -rf /dev/shm/bin_$v; cp -a /dev/shm/bin_m /dev/shm/bin_$v; ln -sf bin_m build/bin_$v; done
cp $S/speed/alt/q_frame.glsl /dev/shm/bin_mn/shaders/frame.glsl          # old noise
cp $S/speed/alt/q_gbuffer.frag /dev/shm/bin_mp/shaders/gbuffer.frag      # old step count
for v in q m; do $S/speed/binshots.sh $v i$v; done; EARLY=0 $S/speed/binshots.sh m ie; for v in mn mp; do $S/speed/binshots.sh $v i$v; done
for v in im ie imn imp; do python3 $S/speed/pcmp.py $v iq | cut -c1-130; done
python3 $S/speed/spots.py im iq $S/speed/out/crown.jpg 29_crown 32 928 240 24_evewalk 1824 208 160 23_eveplaza 1 1 160 2>/dev/null || python3 $S/speed/spots.py im iq $S/speed/out/crown.jpg 29_crown 140 928 280 24_evewalk 1800 208 200
