T=/tmp/claude-0/s/948675706019/scratchpad/trees; cd $T/lodsrc; cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null; ninja -C build 2>&1 | grep -E "error|Linking"
for k in 1 1.25 3; do mkdir -p $T/lb_$k; LODK=$k xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 1024 --shots $T/lodb.txt $T/lb_$k --size 1280 720 --frames 16 2>&1 | grep instanced | sed "s/^/$k /"; done
