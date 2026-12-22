# cmp.sh ALLDIR SEC...: main and this branch, scored on the same machine at the same settings
T=/tmp/claude-0/s/948675706019/scratchpad/trees; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03; shift
{ cd $T/mainsrc; cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null; ninja -C build 2>&1 | tail -1; }
cd $W; cmake -S . -B build >/dev/null; ninja -C build 2>&1 | grep -E "error|FAILED|Linking" | head -5
R=$W python3 $T/pairs.py pa -f 8 -t 512 $* 2>&1 | tail -70; ./build/morningside --walk tests/walks.txt 2>&1 | grep -v " ok " | tail -2
for q in b:$T/mainsrc a:$W; do cd ${q#*:}; mkdir -p $T/tt_${q%%:*}; for n in "" 1; do ( [ -n "$n" ] && export NOTREES=1; xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 256 --shots $T/tris.txt $T/tt_${q%%:*} --size 640 360 --frames 1 2>&1 | grep instanced > $T/tris_${q%%:*}$n.log ); done; done
