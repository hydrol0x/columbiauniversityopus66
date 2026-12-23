# (morningside) frame cost of the brick shader: a wall filling the frame at 1.5 m
O=$1; mkdir -p $O; echo "w overcast 59.6 64.6 48.4 -90 0 55.5 0" > $O/l.txt; P=shaders/facade.glsl; cp $P $O/keep
for v in "1., BK_BACK = .30, BK_TILT = .035, BK_SKY = 1." "1., BK_BACK = 0., BK_TILT = 0., BK_SKY = 0." "1., BK_BACK = .30, BK_TILT = .035, BK_SKY = 1."; do
sed -i "s/const float BK_DEPTH = .*;/const float BK_DEPTH = $v;/" $P; for n in 100 1500; do xvfb-run -a -s "-screen 0 1920x1080x24" ./build/morningside --tex 2048 --shots $O/l.txt $O --size 1920 1080 --frames $n 2>&1 | grep -a "^w:\|rror" | sed "s/^/$n frames, $v /"; done; done; cp $O/keep $P; rm -f $O/keep $O/*.jpg $O/*.msr
