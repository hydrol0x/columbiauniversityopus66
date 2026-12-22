# lf.sh OUT WORK [shots file]: the leafy views of the tree WORK into T/lf/OUT, triangles and times into its log
T=/tmp/claude-0/s/948675706019/scratchpad/trees; cd $2; cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null; ninja -C build 2>&1 | grep -E "error|FAILED"; mkdir -p $T/lf/$1
xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 1024 --shots ${3:-$T/lf.txt} $T/lf/$1 --size 1920 1080 --frames 14 2>&1 | grep -iE "instanced|error|fail"
