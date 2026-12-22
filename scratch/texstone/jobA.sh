. /tmp/claude-0/s/948675706019/scratchpad/texstone/env.inc
O=$S/texstone; [ build/morningside -nt src/render.cpp ] && [ build/morningside -nt src/area_uppercampus.cpp ] || ninja -C build | tail -1; for n in 04_limestone 25_terracotta; do [ -s $O/out/${n}_h.jpg ] && [ $O/out/${n}_h.jpg -nt tools/cook_walls.py ] || python3 tools/cook_walls.py $S/walls/src $O/out ${n#*_}; done; for n in 04_limestone 25_terracotta; do for k in c n h; do [ $O/out/${n}_$k.jpg -nt assets/textures/${n}_$k.jpg ] && cp $O/out/${n}_$k.jpg assets/textures/; done; done
FRAMES=5 python3 $S/reshoot.py $O/shots $(cat $O/secs.txt)
[ -s $O/cl1.txt ] && { mkdir -p $O/cl; xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $O/cl1.txt $O/cl --size 1280 720 --frames 8; }
