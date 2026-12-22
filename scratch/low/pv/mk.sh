. /tmp/claude-0/s/948675706019/scratchpad/low/e.sh; set -e
[ $L/pv/pv.o -nt $L/pv/pv.cpp ] || g++ -std=c++17 -O2 -ffast-math -march=native -w -Isrc -Ithird_party $L/pv/pv.cpp -c -o $L/pv/pv.o
g++ -std=c++17 -O1 -march=native -Isrc -Ithird_party src/b_low.cpp -c -o $L/pv/b_low.o
g++ -o $L/pv/pv $L/pv/pv.o $L/pv/b_low.o $(ls build/CMakeFiles/morningside.dir/src/*.o | grep -v "main.cpp.o\|b_low.cpp.o") -lpthread
