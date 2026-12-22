. /tmp/claude-0/s/948675706019/scratchpad/texstone/env.inc
O=$S/texstone; for n in 04_limestone 25_terracotta; do for k in c n h; do [ $O/out/${n}_$k.jpg -nt assets/textures/${n}_$k.jpg ] && cp $O/out/${n}_$k.jpg assets/textures/; done; done
mkdir -p $O/cl; xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $O/$1 $O/cl --size 1280 720 --frames 10
