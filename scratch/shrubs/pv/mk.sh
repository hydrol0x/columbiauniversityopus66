set -e
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a; PV=/tmp/claude-0/s/948675706019/scratchpad/shrubs/pv
g++ -std=c++17 -O2 -Isrc -Ithird_party -c src/area_shrubs.cpp -o $PV/s.o & 
[ $PV/p.o -nt $PV/preview.cpp ] || g++ -std=c++17 -O2 -Isrc -Ithird_party -c $PV/preview.cpp -o $PV/p.o
wait; g++ -o $PV/preview $PV/p.o $PV/s.o $PV/o/*.o /usr/lib/x86_64-linux-gnu/libglfw.so.3.3 -lGL -lpthread -ldl
