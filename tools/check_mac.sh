#!/bin/bash
# Compiles every source file (syntax only, clang on Linux) with the number types of a Mac: there uint64_t is unsigned long long and
# size_t unsigned long, two different types, so that std::min(size_t, uint64_t) is an error which Linux never shows.
# Prints nothing if all is well. Lines within #ifdef __APPLE__ and the Mac's own headers are not covered.
# With names of files it looks at these only: tools/check_mac.sh src/kept.cpp
cd "$(dirname "$0")/.." || exit 1; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
cat > "$T/pre.h" <<'H'
#include <cstdint>
#include <cstddef>
#include <inttypes.h>
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <filesystem>
#include <fstream>
#include <functional>
#include <future>
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <mutex>
#include <numeric>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <fcntl.h>
#include <unistd.h>
#include <dlfcn.h>
using mac_u64 = unsigned long long; using mac_i64 = long long;
namespace std { using ::mac_u64; using ::mac_i64; }
#define uint64_t mac_u64
#define int64_t mac_i64
H
export P="$T/pre.h.pch" F="-std=c++17 -O0 -march=x86-64-v3 -ffast-math -Isrc -Ithird_party -w -DASSET_ROOT=\"x\""
clang++ $F -x c++-header "$T/pre.h" -o "$P" || exit 1
[ $# -gt 0 ] && L="$*" || L=$(ls -S src/*.cpp)
O=$(printf '%s\n' $L | nice xargs -P "${JOBS:-4}" -I{} sh -c 'clang++ $F -include-pch $P -fsyntax-only {} 2>&1 | grep -a "error:" | cut -c1-300 | head -5')
[ -z "$O" ] || { printf '%s\n' "$O"; exit 1; }
