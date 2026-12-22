# cmp2.sh SEC...: current main (main2 -> pb2) and this branch (-> pa2) at the same settings; walk test; triangle counts
T=/tmp/claude-0/s/948675706019/scratchpad/trees; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03; shift
for d in $T/main2 $W; do cd $d; cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null; ninja -C build 2>&1 | grep -E "error|FAILED|Linking" | head -5; done
cd $W; R=$T/main2 python3 $T/pairs.py pb2 -f 8 -t 512 $* 2>&1 | tail -1; R=$W python3 $T/pairs.py pa2 -f 8 -t 512 $* 2>&1 | tail -1; ./build/morningside --walk tests/walks.txt 2>&1 | grep -v " ok " | tail -3
for q in b:$T/main2 a:$W; do cd ${q#*:}; mkdir -p $T/tt_${q%%:*}; xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 256 --shots $T/tris.txt $T/tt_${q%%:*} --size 640 360 --frames 1 2>&1 | grep instanced > $T/tris2_${q%%:*}.log; done
