#!/bin/bash
# The newest trial version on this computer, in one line and in a folder of its own beside the ordinary copy:
#   curl -fsSL https://raw.githubusercontent.com/hydrol0x/columbiauniversityopus66/claude/vigilant-cori-keo2c1/tools/try.sh | bash
# fetches it (or what is new), builds it, takes all check pictures and leaves one zip to hand on. "| bash -s play" starts the game instead; "| bash -s bench" measures how fast it runs here; "| bash -s corners" measures whether a Mac draws faster with its triangles turned (four runs into one file); "| bash -s rooms" builds and starts the version with the insides of the buildings.
main() {
    set -e; local what=${1:-pictures} branch=claude/vigilant-cori-keo2c1 dir="$HOME/columbia-preview" url=https://github.com/hydrol0x/columbiauniversityopus66.git
    [ "$what" = rooms ] && branch=claude/interiors dir="$HOME/columbia-interiors"
    [ "$what" = corners ] && branch=claude/device-test dir="$HOME/columbia-corners"
    for t in git cmake; do command -v $t > /dev/null || { echo "$t is missing. See \"Download and build\" in the README."; exit 1; }; done
    if [ -d "$dir/.git" ]; then echo "Fetching what is new ..."; cd "$dir"; git fetch --depth 1 origin "$branch"; git reset -q --hard FETCH_HEAD; else echo "Downloading into $dir ..."; git clone --depth 1 --branch "$branch" "$url" "$dir"; cd "$dir"; fi
    git log -1 --format='Version %h: %s'; [ -d build ] || cmake -S . -B build -DCMAKE_BUILD_TYPE=Release > /dev/null
    echo "Building; the first time takes several minutes ..."; cmake --build build -j "$(getconf _NPROCESSORS_ONLN)"
    if [ "$what" = pictures ]; then echo "Taking the pictures ..."; bash tools/preview.sh < /dev/null; echo "To walk around in this version: cd $dir && ./build/morningside"; elif [ "$what" = corners ]; then echo "Measuring four times by turns, some minutes each; please leave the window in front and the mouse alone ..."; : > "$HOME/columbia-corners.txt"; for first in 0 1 1 0; do rm -f bench.txt; if [ $first = 1 ]; then FIRST=1 ./build/morningside --bench < /dev/null; else ./build/morningside --bench < /dev/null; fi; { echo "== triangles turned: $first"; cat bench.txt; } >> "$HOME/columbia-corners.txt"; done; echo "The numbers are in $HOME/columbia-corners.txt"; elif [ "$what" = bench ]; then echo "Measuring for some minutes; please leave the window in front and the mouse alone ..."; ./build/morningside --bench < /dev/null; [ -f bench.txt ] && cp bench.txt "$HOME/columbia-bench.txt" && echo "The numbers are in $HOME/columbia-bench.txt"; else ./build/morningside < /dev/null; fi
}
main "$@"
