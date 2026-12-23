set -e; H=$1; shift; for f in core mesh world stb; do [ $H/$f.o -nt src/$f.cpp ] || g++ -std=c++17 -O2 -w -Isrc -Ithird_party -c src/$f.cpp -o $H/$f.o; done
g++ -std=c++17 -O2 -w -Isrc -Ithird_party $H/hole.cpp $H/core.o $H/mesh.o $H/world.o $H/stb.o -Wl,--unresolved-symbols=ignore-all -lpthread -o $H/hole; $H/hole $@
