# ninja build in my own work tree; the first remote configure had picked Makefiles
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a9896617d2dd455f8 || exit 1; H=/tmp/claude-0/s/948675706019/scratchpad/hartley2
grep -q "GENERATOR:INTERNAL=Ninja" build/CMakeCache.txt || rm -rf build/CMakeCache.txt build/CMakeFiles
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache 2>&1 | tail -1
ninja -C build 2>&1 | grep -E "error|warning|FAILED|Linking|no work"; [ -x build/morningside ] || exit 1; cp build/morningside $H/bin_g
cd build; C=$(ninja -t commands morningside | grep 'src/b_hartley.cpp$' | sed "s#-c .*#-c $H/before/b_hartley_first.cpp#; s#CMakeFiles/morningside.dir/src/b_hartley.cpp.o#$H/before/b_hartley.o#g"); eval "$C" || exit 1
L=$(ninja -t commands morningside | tail -1 | sed "s#CMakeFiles/morningside.dir/src/b_hartley.cpp.o#$H/before/b_hartley.o#; s#-o morningside#-o $H/bin_first2#"); eval "$L"; ls -la $H/bin_g $H/bin_first2; cd ..
xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --walk tests/walks.txt > $H/walk2.log 2>&1; echo "walk exit $?"; tail -1 $H/walk2.log
