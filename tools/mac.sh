#!/bin/bash
# A second Claude Code, on the owner's Mac, in one line and in a folder of its own (~/columbia-mac):
#   curl -fsSL https://raw.githubusercontent.com/hydrol0x/columbiauniversityopus66/claude/vigilant-cori-keo2c1/tools/mac.sh | bash
# fetches the newest trial version, builds it and starts Claude Code there with docs/MAC.md as its task. The same line again carries on where it stopped.
main() {
    set -e; local dir="$HOME/columbia-mac" base=claude/vigilant-cori-keo2c1 own=claude/mac url=https://github.com/hydrol0x/columbiauniversityopus66.git
    for t in git cmake; do command -v $t > /dev/null || { echo "$t is missing. See \"Download and build\" in the README."; exit 1; }; done
    [ -d "$dir/.git" ] || { echo "Downloading into $dir ..."; git clone --filter=blob:none --single-branch --branch "$base" "$url" "$dir"; }
    cd "$dir"; git fetch -q origin "+refs/heads/$base:refs/remotes/origin/$base"; git fetch -q origin "+refs/heads/$own:refs/remotes/origin/$own" 2> /dev/null || true
    if [ -n "$(git status --porcelain --untracked-files=no)" ]; then echo "There is unfinished work in $dir; it is left as it is."
    elif git rev-parse -q --verify "refs/heads/$own" > /dev/null; then git switch -q "$own"; git merge -q --no-edit "origin/$base" || { git merge --abort; echo "The newest version does not merge by itself; Claude will do it."; }
    elif git rev-parse -q --verify "refs/remotes/origin/$own" > /dev/null; then git switch -q -c "$own" --no-track "origin/$own"; git merge -q --no-edit "origin/$base" || { git merge --abort; echo "The newest version does not merge by itself; Claude will do it."; }
    else git switch -q -c "$own" --no-track "origin/$base"; fi
    [ -d build ] || cmake -S . -B build -DCMAKE_BUILD_TYPE=Release > /dev/null; echo "Building; the first time takes several minutes ..."; cmake --build build -j "$(getconf _NPROCESSORS_ONLN)"
    if ! command -v claude > /dev/null; then echo; echo "Claude Code is not installed here. Install it as described on https://code.claude.com/docs/en/setup , then run the same line again."; exit 1; fi
    echo "Starting Claude Code in $dir ..."; exec claude "You are the Claude Code that runs on the owner's Mac. Read docs/MAC.md in this folder first and work through it." < /dev/tty
}
main "$@"
